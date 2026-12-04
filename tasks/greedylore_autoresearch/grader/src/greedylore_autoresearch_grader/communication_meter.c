/* NCCL 2.20 ABI interposer. Counts canonical sent volume, not physical traffic. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <limits.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

typedef void *Comm;
typedef void *Stream;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static long double bytes = 0;
static unsigned long long calls = 0;
static int active = 0, invalid = 0;
static void bad(void) { pthread_mutex_lock(&lock); invalid = 1; pthread_mutex_unlock(&lock); }
static void *cached_symbol(_Atomic(void *) *address, const char *name, const char *soname) {
    void *cached = atomic_load_explicit(address, memory_order_acquire);
    if (cached) return cached;

    void *p = dlsym(RTLD_NEXT, name);
    void *handle;
    if (p) {
        /* Keep the actual provider mapped, including a global override. */
        Dl_info provider;
        handle = dladdr(p, &provider) && provider.dli_fname
            ? dlopen(provider.dli_fname, RTLD_NOW | RTLD_NOLOAD) : NULL;
    } else {
        /* Python extensions can load their dependencies into a local ELF scope. */
        handle = dlopen(soname, RTLD_NOW | RTLD_NOLOAD);
        if (handle) p = dlsym(handle, name);
    }
    if (!handle) return p;

    /* The successful publisher keeps one loader reference for this address. */
    if (p && atomic_compare_exchange_strong_explicit(
            address, &cached, p, memory_order_acq_rel, memory_order_acquire))
        return p;
    dlclose(handle);
    if (cached) return cached;
    return p;
}

#define DEFINE_NCCL_RESOLVER(name)                                             \
    static void *resolve_##name(void) {                                        \
        static _Atomic(void *) address;                                       \
        void *p = cached_symbol(&address, #name, "libnccl.so.2");                \
        if (!p) bad();                                                        \
        return p;                                                             \
    }

DEFINE_NCCL_RESOLVER(ncclCommCount)
DEFINE_NCCL_RESOLVER(ncclCommUserRank)
DEFINE_NCCL_RESOLVER(ncclAllReduce)
DEFINE_NCCL_RESOLVER(ncclAllGather)
DEFINE_NCCL_RESOLVER(ncclReduceScatter)
DEFINE_NCCL_RESOLVER(ncclBroadcast)
DEFINE_NCCL_RESOLVER(ncclReduce)
DEFINE_NCCL_RESOLVER(ncclSend)
DEFINE_NCCL_RESOLVER(ncclRecv)
DEFINE_NCCL_RESOLVER(ncclGroupStart)
DEFINE_NCCL_RESOLVER(ncclGroupEnd)

static int communication_world_size(void) {
    /* The grader supplies one world size in the worker's launch environment. */
    static atomic_int world_size;
    int expected = atomic_load_explicit(&world_size, memory_order_relaxed);
    if (expected) return expected;
    const char *configured = getenv("CORAL_COMMUNICATION_WORLD_SIZE");
    if (!configured) return 0;
    long parsed = strtol(configured, NULL, 10);
    if (parsed <= 0 || parsed > INT_MAX) return 0;
    if (atomic_compare_exchange_strong_explicit(
            &world_size, &expected, (int)parsed, memory_order_relaxed, memory_order_relaxed))
        return (int)parsed;
    return expected;
}
int coral_comm_begin(void) {
    pthread_mutex_lock(&lock);
    if (active) invalid = 1;
    bytes = 0; calls = 0; active = 1;
    int result = invalid;
    pthread_mutex_unlock(&lock);
    return result;
}
/* Metadata is a JSON object serialized by the host-owned Python helper. */
int coral_comm_end(const char *path, const char *metadata) {
    pthread_mutex_lock(&lock);
    if (!active) invalid = 1;
    active = 0;
    FILE *f = fopen(path, "a");
    if (!f) { invalid = 1; pthread_mutex_unlock(&lock); return 1; }
    int failed = fprintf(f, "{\"metadata\":%s,\"sent_bytes\":%.20Lg,\"collective_calls\":%llu,\"valid\":%s}\n",
        metadata, bytes, calls, invalid ? "false" : "true") < 0;
    if (fflush(f)) failed = 1;
    if (fclose(f)) failed = 1;
    if (failed) invalid = 1;
    int result = invalid;
    pthread_mutex_unlock(&lock);
    return result;
}
static void count(size_t elements, int dtype, Comm comm, Stream stream, int operation, int root) {
    int width;
    switch (dtype) {
        case 0: case 1: width = 1; break;
        case 2: case 3: case 7: width = 4; break;
        case 4: case 5: case 8: width = 8; break;
        case 6: case 9: width = 2; break;
        default: bad(); return;
    }
    int (*size_fn)(Comm, int *) = resolve_ncclCommCount();
    int (*rank_fn)(Comm, int *) = resolve_ncclCommUserRank();
    int n = 0, rank = -1;
    if (!size_fn || !rank_fn || size_fn(comm, &n) || rank_fn(comm, &rank) || n < 1 || rank < 0 || rank >= n) { bad(); return; }
    static _Atomic(void *) capture_address;
    int (*capture)(Stream, int *) =
        cached_symbol(&capture_address, "cudaStreamIsCapturing", "libcudart.so.12");
    int capturing = 0;
    if (!capture || capture(stream, &capturing) || capturing) { bad(); return; }
    if (n > communication_world_size()) { bad(); return; }
    long double amount = (long double)elements * width;
    switch (operation) {
        case 0: amount *= 2.0L * (n - 1) / n; break; /* AllReduce */
        case 1: case 2: amount *= n - 1; break; /* AllGather input / ReduceScatter output */
        case 3: amount *= rank == root ? n - 1 : 0; break; /* Broadcast */
        case 4: amount *= rank == root ? 0 : 1; break; /* Reduce */
        case 5: break; /* Send */
        case 6: amount = 0; break; /* Recv */
        default: bad(); return;
    }
    pthread_mutex_lock(&lock);
    if (active) { bytes += amount; calls++; }
    pthread_mutex_unlock(&lock);
}
#define FINISH(call) do { int rc = (call); if (rc) bad(); return rc; } while (0)
int ncclAllReduce(const void *s, void *r, size_t c, int t, int op, Comm g, Stream st) {
    int (*f)(const void *,void *,size_t,int,int,Comm,Stream)=resolve_ncclAllReduce();
    if (!f) return 2; count(c,t,g,st,0,0); FINISH(f(s,r,c,t,op,g,st));
}
int ncclAllGather(const void *s, void *r, size_t c, int t, Comm g, Stream st) {
    int (*f)(const void *,void *,size_t,int,Comm,Stream)=resolve_ncclAllGather();
    if (!f) return 2; count(c,t,g,st,1,0); FINISH(f(s,r,c,t,g,st));
}
int ncclReduceScatter(const void *s, void *r, size_t c, int t, int op, Comm g, Stream st) {
    int (*f)(const void *,void *,size_t,int,int,Comm,Stream)=resolve_ncclReduceScatter();
    if (!f) return 2; count(c,t,g,st,2,0); FINISH(f(s,r,c,t,op,g,st));
}
int ncclBroadcast(const void *s, void *r, size_t c, int t, int root, Comm g, Stream st) {
    int (*f)(const void *,void *,size_t,int,int,Comm,Stream)=resolve_ncclBroadcast();
    if (!f) return 2; count(c,t,g,st,3,root); FINISH(f(s,r,c,t,root,g,st));
}
int ncclBcast(void *p, size_t c, int t, int root, Comm g, Stream st) {
    /* Delegate once through our Broadcast wrapper to avoid duplicate accounting. */
    return ncclBroadcast(p,p,c,t,root,g,st);
}
int ncclReduce(const void *s, void *r, size_t c, int t, int op, int root, Comm g, Stream st) {
    int (*f)(const void *,void *,size_t,int,int,int,Comm,Stream)=resolve_ncclReduce();
    if (!f) return 2; count(c,t,g,st,4,root); FINISH(f(s,r,c,t,op,root,g,st));
}
int ncclSend(const void *p, size_t c, int t, int peer, Comm g, Stream st) {
    int (*f)(const void *,size_t,int,int,Comm,Stream)=resolve_ncclSend();
    if (!f) return 2; count(c,t,g,st,5,peer); FINISH(f(p,c,t,peer,g,st));
}
int ncclRecv(void *p, size_t c, int t, int peer, Comm g, Stream st) {
    int (*f)(void *,size_t,int,int,Comm,Stream)=resolve_ncclRecv();
    if (!f) return 2; count(c,t,g,st,6,peer); FINISH(f(p,c,t,peer,g,st));
}
/* Not part of the pinned supported API; never silently report zero. */
int ncclAllToAll(const void *s, void *r, size_t c, int t, Comm g, Stream st) {
    (void)s;(void)r;(void)c;(void)t;(void)g;(void)st; bad(); return 5;
}

int ncclGroupStart(void) {
    int (*f)(void) = resolve_ncclGroupStart();
    if (!f) return 2;
    FINISH(f());
}
int ncclGroupEnd(void) {
    int (*f)(void) = resolve_ncclGroupEnd();
    if (!f) return 2;
    FINISH(f());
}
