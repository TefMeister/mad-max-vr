
#include "cbfp_internal.h"
#include "cbfp_glide.c"
int main(void) { double ms, p[3], o[3]; while (scanf("%lf %lf %lf %lf", &ms, p, p+1, p+2) == 4) { glide_place(p, ms, o); printf("%.9f %.9f %.9f\n", o[0], o[1], o[2]); } return 0; }
