/* fuzz SEED SECONDS: random puzzles, the old solver against the new one called directly (no way back): same x, cuts, moves and price wanted */
#include "level_solver.c"
#include "common.h"
static uint64_t st; static uint32_t R(uint32_t n){return (uint32_t)(rng_next(&st)>>33)%n;}
int main(int c,char**v){(void)c;st=strtoull(v[1],0,10);double end=now()+atof(v[2]);long done=0,bad=0,fell=0,big=0;
 while(now()<end){int kind=R(6);int32_t n=1+R(kind==0?8:kind==1?60:kind==2?400:kind==3?3000:kind==4?1500:20000);int64_t m=1+(int64_t)n*(1+R(6))/(1+R(2));
  int32_t*p=malloc(4*m),*q=malloc(4*m),*k=malloc(4*m),*u=malloc(4*m),*d=malloc(4*m),*x=malloc(4*n),*y=malloc(4*n),*x0=malloc(4*n),*truth=malloc(4*n);
  int w=1+R(3)*R(1000)+R(3),span=1+R(40),kr=1+R(4),noise=R(60),grid=R(3),side=1;while(side*side<n)side++;int wild=R(12)==0;
  for(int i=0;i<n;i++)truth[i]=grid?(i/side)*span/side+(i%side)/7:(int)R(span);
  for(int64_t t=0;t<m;t++){int a=R(n),b;if(grid){int s=R(4);b=s==0?a+1:s==1?a+side:s==2?a+side+1:a+2*side;if(b>=n)b=a>0?a-1:a;}else b=R(8)?R(n):0;
   if(a==b){b=(a+1)%n;} if(a>b&&R(10)){int z=a;a=b;b=z;}p[t]=a;q[t]=b;k[t]=(int)R(100)<noise?(int)R(2*kr+1)-kr:truth[b]-truth[a];if(!wild&&abs(k[t])>40)k[t]%=40;
   u[t]=1+R(w);d[t]=R(2)?u[t]:1+(int)R(w);if(wild&&R(5)==0)u[t]=1000000-R(5);}
  if(R(2)){for(int i=0;i<n;i++)x0[i]=0;}else for(int i=0;i<n;i++)x0[i]=(int)R(9)-4;
  if(R(2)){/* sorted by p like the tracer's */ int32_t*F=calloc(n+2,4);int32_t*o=malloc(4*m);for(int64_t t=0;t<m;t++){if(p[t]>q[t]){int z=p[t];p[t]=q[t];q[t]=z;k[t]=-k[t];z=u[t];u[t]=d[t];d[t]=z;}F[p[t]+1]++;}for(int i=0;i<n;i++)F[i+1]+=F[i];for(int64_t t=0;t<m;t++)o[F[p[t]]++]=t;
   int32_t**A[5]={&p,&q,&k,&u,&d};for(int j=0;j<5;j++){int32_t*z=malloc(4*m);for(int64_t t=0;t<m;t++)z[t]=(*A[j])[o[t]];free(*A[j]);*A[j]=z;}free(F);free(o);}
  int step=1<<R(6);memcpy(x,x0,4*n);memcpy(y,x0,4*n);int64_t l1[3],l2[3];
  setenv("HX_TURNS_OLD","1",1);int64_t r1=hx_level_minimize(n,m,p,q,k,u,d,x,step,l1);unsetenv("HX_TURNS_OLD");for(int h=0;h<4;h++){memcpy(y,x0,4*n);if(h==1)setenv("HX_TURNS_PLAIN","1",1);else unsetenv("HX_TURNS_PLAIN");setenv("HX_TURNS_SHRINK",h==2?"0":"2",1);setenv("HX_TURNS_THREADS",h==3?"3":"1",1);
   int64_t r2=n<2?r1:hx_turns_minimize(n,m,p,q,k,u,d,y,step,l2);if(n<2)continue;
   if(r2<0){if(r1>=0)fell++;}else if(memcmp(x,y,4*n)||r1!=r2||l1[1]!=l2[1]||l1[2]!=l2[2]){if(!bad)printf("DIFFERENT seed %s puzzle %ld kind %d n %d m %lld step %d cuts %lld %lld energy %lld %lld\n",v[1],done,kind,n,(long long)m,step,(long long)r1,(long long)r2,(long long)l1[2],(long long)l2[2]);bad++;}}
  if(l1[0]>20)big++;done++;free(p);free(q);free(k);free(u);free(d);free(x);free(y);free(x0);free(truth);}
 printf("seed %s: %ld puzzles (%ld with over 20 cuts), %ld different, %ld refused\n",v[1],done,big,bad,fell);return bad>0||fell>0;}
