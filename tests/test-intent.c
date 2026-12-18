#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef long long IP;
static unsigned char hiMask[176*176],customSprite[3872];
static void *clearbuf(void *p,int v,unsigned long n){return memset(p,v,n);}
static int clamp(int v,int a,int b){return v<a?a:v>b?b:v;}
static const char *skip(const char*p){while(*p==' '||*p=='\t'||*p=='\r'||*p=='\n')p++;return p;}
#include "../app/src/intent.h"
static char drawing[4096];
static int mirrorDrawing;
/* Include the production parser and rasterizer. */
#include "render-fixture.h"
int main(void){
 const char *prompts[]={"pool hall","pool billiards","billiards","pool table","swimming pool","water treatment","racetrack","horse racetrack","bank tower","skyscraper","Toronto City Hall"};
 const char *contexts[]={"Civic","Civic","Civic","Civic","Water","Water","Civic","Civic","Civic","Zoning","Civic"};
 int allowed[][3]={{0,1,2},{0,1,2},{0,1,2},{1,2,-1},{3,3,3},{-4,-4,-4},{4,-5,4},{5,5,5},{-3,-3,-3},{-2,-2,-2},{6,6,6}};
 int count=0;
 for(int p=0;p<11;p++)for(unsigned seed=0;seed<3;seed++){
  int id=resolveintent(prompts[p],contexts[p],seed);
  assert(id==allowed[p][seed]);const char*d=intentdrawing(id);assert(d);
  strcpy(drawing,d);mirrorDrawing=seed%2;
  assert(renderdrawing());count++;
 }
 assert(resolveintent("parking garage","Civic",0)==999);
 assert(resolveintent("pool","Water",0)==3);
 printf("%d subject/variant raster checks passed\n",count);
}
