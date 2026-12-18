#include <stdio.h>
#include <string.h>
#include <assert.h>
typedef long long IP;
static unsigned char sourceThumb[88*88*4],sampleDisplay[88*88*4],importSprite[3872];
static unsigned char colorSprite[44*44*4];
static int thumbLeft=4,thumbTop=4,thumbWidth=80,thumbHeight=80,traceValid,preserveColor,colorReady,sampled,waitingSample;
#include "../app/src/trace.c"
int main(void){
 for(int y=4;y<84;y++)for(int x=4;x<84;x++){
  int p=(y*88+x)*4,dx=x-44,dy=y-44,rr=dx*dx+dy*dy;
  int v=rr<30*30&&rr>13*13?20:255;
  sourceThumb[p]=sourceThumb[p+1]=sourceThumb[p+2]=v;sourceThumb[p+3]=255;
 }
 assert(vectorizeimage());assert(traceValid&&colorReady&&sampled);
 assert(importSprite[(22*44+22)*2]==0);
 int filled=0;for(int i=0;i<3872;i+=2)filled+=importSprite[i];assert(filled>10000);
 memset(sourceThumb,0,sizeof(sourceThumb));sampled=traceValid=colorReady=0;
 assert(!vectorizeimage());
 preserveColor=1;assert(!vectorizeimage());
 for(int y=4;y<84;y++)for(int x=4;x<84;x++){int p=(y*88+x)*4;sourceThumb[p]=sourceThumb[p+1]=sourceThumb[p+2]=100;sourceThumb[p+3]=255;}
 assert(vectorizeimage());assert(!traceValid&&colorReady);
 puts("Trace, hole preservation, empty mask and colour fallback passed");
}
