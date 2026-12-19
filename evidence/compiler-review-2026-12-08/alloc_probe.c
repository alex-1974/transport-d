#include <stddef.h>
#include <errno.h>
static size_t armed, calls, bytes, fail_at;
extern int __real_posix_memalign(void **, size_t, size_t);
void review_arm(size_t n) { armed=1; calls=0; bytes=0; fail_at=n; }
void review_disarm(void) { armed=0; }
size_t review_calls(void) { return calls; }
size_t review_bytes(void) { return bytes; }
int __wrap_posix_memalign(void **p, size_t a, size_t n) {
    if (armed && ++calls == fail_at) return ENOMEM;
    int result=__real_posix_memalign(p,a,n);
    if(armed && result==0) bytes+=n;
    return result;
}
