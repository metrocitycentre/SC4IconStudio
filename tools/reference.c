/* Test-only executable. The generated include contains the unmodified C
   renderer from the preserved v0.3.0 source. Never linked to the Qt app. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned short W;
typedef unsigned int U;
typedef long long IP;
typedef void* H;
#define COUNT(a) ((int)(sizeof(a)/sizeof((a)[0])))
#include "template.h"
#include "sprites.h"
#include "catalog.h"
static int activeTab,genReady=1,sampled=1,ready,preserveColor;
static int mi,si,ci;
static H genmain=(H)1,importmain=(H)2,maincombo=(H)3,gensub=(H)4,importsub=(H)5,subcombo=(H)6,mainwin;
static int sel(H h){return (long)h<=3?mi:si;}
static int iconindex(void){return ci;}
static unsigned char pixels[176*44*4],preview[176*44*4],customSprite[3872],importSprite[3872],colorSprite[44*44*4];
static unsigned char sourceThumb[88*88*4],sampleDisplay[88*88*4];
static int thumbLeft=4,thumbTop=4,thumbWidth=80,thumbHeight=80,traceValid,colorReady,waitingSample;
#include "trace.c"
static int InvalidateRect(H h,void*p,int n){return 1;}
#include "reference-render.inc"
#include "reference-encode.inc"
static void save(const char*dir,const char*name){
 char path[1024];snprintf(path,sizeof(path),"%s/%s.png",dir,name);
 generate();int n=encode();FILE*f=fopen(path,"wb");if(!f)exit(2);fwrite(png,1,n,f);fclose(f);
}
int main(int argc,char**argv){
 if(argc!=2)return 1;
 for(mi=0;mi<COUNT(menus);mi++)for(si=0;si<menus[mi].count;si++){
  ci=menus[mi].subs[si].icons[0];activeTab=0;
  char name[80];snprintf(name,sizeof(name),"menu-%d-sub-%d",mi,si);save(argv[1],name);
 }
 mi=1;si=0;ci=menus[1].subs[0].icons[0];activeTab=0;save(argv[1],"zoning-residential");
 si=1;ci=menus[1].subs[si].icons[0];save(argv[1],"zoning-commercial");si=2;ci=menus[1].subs[si].icons[0];save(argv[1],"zoning-industrial");
 /* Synthetic ring with a hole, traced by the original implementation. */
 for(int y=0;y<88;y++)for(int x=0;x<88;x++){
  int p=(y*88+x)*4,dx=x-44,dy=y-44,r=dx*dx+dy*dy,v=(r<30*30&&r>13*13)?20:255;
  sourceThumb[p]=sourceThumb[p+1]=sourceThumb[p+2]=v;sourceThumb[p+3]=255;
 }
 char inputpath[1024];snprintf(inputpath,sizeof(inputpath),"%s/import-source.rgba",argv[1]);
 FILE*input=fopen(inputpath,"wb");if(!input)return 4;
 fwrite(sourceThumb,1,sizeof(sourceThumb),input);fclose(input);
 if(!vectorizeimage())return 3;
 activeTab=1;mi=0;si=0;preserveColor=0;save(argv[1],"import-traced");
 preserveColor=1;save(argv[1],"import-colour");
 return 0;
}
