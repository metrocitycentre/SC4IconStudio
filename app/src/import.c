/* Session-only image import. GDI+ decodes supported images into a bounded
   thumbnail. The sample is a local raster placeholder until AI tracing is added. */
typedef struct {U version;void*debug;int suppressThread,suppressCodecs;} GPSTART;
extern int GdiplusStartup(UP*,const GPSTART*,void*),GdipCreateBitmapFromFile(const W*,H*);
extern void GdiplusShutdown(UP);
extern int GdipGetImageWidth(H,U*),GdipGetImageHeight(H,U*),GdipGetImageRawFormat(H,void*);
extern int GdipCreateBitmapFromScan0(int,int,int,int,unsigned char*,H*);
extern int GdipGetImageGraphicsContext(H,H*),GdipDrawImageRectI(H,H,int,int,int,int);
extern int GdipSetInterpolationMode(H,int),GdipDeleteGraphics(H),GdipDisposeImage(H);

typedef struct {
 U size;H owner,instance;const W*filter;W*custom;U maxCustom,index;
 W*file;U maxFile;W*title;U maxTitle;const W*dir,*caption;U flags;
 W fileOffset,extension;const W*defExt;IP data;H hook;const W*templ;void*reserved;U reserved2,flagsEx;
} OPENFILE;
extern int GetOpenFileNameW(OPENFILE*);
static UP gpToken;




static int imageformat(const GUID*g){
 const unsigned char tail[]={0x9d,0x7b,0,0,0xf8,0x1e,0xf3,0x2e};
 if(g->b!=0x0728||g->c!=0x11d3)return 0;
 for(int i=0;i<8;i++)if(g->d[i]!=tail[i])return 0;
 return g->a==0xb96b3cae||g->a==0xb96b3caf||g->a==0xb96b3cb0;
}
static void pickimage(void){
 OPENFILE o={0};W selected[1024];copy(selected,importPath,1024);
 o.size=sizeof(o);o.owner=mainwin;o.filter=L"Image files\0*.jpg;*.jpeg;*.gif;*.png\0JPEG\0*.jpg;*.jpeg\0GIF\0*.gif\0PNG\0*.png\0\0";
 o.file=selected;o.maxFile=1024;o.caption=L"Select an icon image";o.flags=0x1800|0x8;
 if(GetOpenFileNameW(&o)){copy(importPath,selected,1024);SetWindowTextW(importedit,importPath);}
}
static void clearimport(void){
 imported=sampled=waitingSample=traceValid=colorReady=0;loadedPath[0]=importPath[0]=0;
 memset(sourceThumb,0,sizeof(sourceThumb));memset(sourceDisplay,0,sizeof(sourceDisplay));
 memset(sampleDisplay,0,sizeof(sampleDisplay));memset(importSprite,0,sizeof(importSprite));
 if(importedit)SetWindowTextW(importedit,L"");
}
static int loadimage(void){
 GetWindowTextW(importedit,importPath,1024);
 H image=0,bmp=0,graphics=0;U w=0,h=0;GUID format={0};int ok=0;
 if(!gpToken||!importPath[0]||GdipCreateBitmapFromFile(importPath,&image))goto done;
 if(GdipGetImageRawFormat(image,&format)||!imageformat(&format)||
    GdipGetImageWidth(image,&w)||GdipGetImageHeight(image,&h)||!w||!h)goto done;
 memset(sourceThumb,0,sizeof(sourceThumb));
 if(GdipCreateBitmapFromScan0(88,88,88*4,0x26200a,sourceThumb,&bmp)||
    GdipGetImageGraphicsContext(bmp,&graphics))goto done;
 GdipSetInterpolationMode(graphics,7);
 int dw=80,dh=80;
 if(w>h)dh=(int)(((UP)h*80)/w);else dw=(int)(((UP)w*80)/h);
 if(dw<1)dw=1;if(dh<1)dh=1;
 thumbLeft=(88-dw)/2;thumbTop=(88-dh)/2;thumbWidth=dw;thumbHeight=dh;
 if(GdipDrawImageRectI(graphics,image,(88-dw)/2,(88-dh)/2,dw,dh))goto done;
 ok=1;
 done:
 if(graphics)GdipDeleteGraphics(graphics);if(bmp)GdipDisposeImage(bmp);if(image)GdipDisposeImage(image);
 if(!ok){MessageBoxW(mainwin,L"Cannot load this image. Choose a valid JPG, GIF or PNG file.",L"Import",0x30);status(L"Image import failed.");return 0;}
 imported=1;sampled=traceValid=colorReady=0;copy(loadedPath,importPath,1024);memset(sampleDisplay,0,sizeof(sampleDisplay));
 status(L"Image imported. Generate a sample preview to continue.");InvalidateRect(mainwin,0,1);return 1;
}
#include "trace.c"
static void drawcircle(H dc,int x,int y,const unsigned char*src,int show){
 static unsigned char display[88*88*4];
 for(int yy=0;yy<88;yy++)for(int xx=0;xx<88;xx++){
  int p=(yy*88+xx)*4,dx=xx-44,dy=yy-44,bg=((xx/8+yy/8)&1)?66:48;
  int a=show?src[p+3]:0;
  if(dx*dx+dy*dy>43*43)a=0,bg=255;
  for(int k=0;k<3;k++)display[p+k]=(unsigned char)((src[p+k]*a+bg*(255-a)+127)/255);
  display[p+3]=255;
 }
 BMI bi={0};bi.size=40;bi.width=88;bi.height=-88;bi.planes=1;bi.bits=32;
 StretchDIBits(dc,x,y,88,88,0,0,88,88,display,&bi,0,0x00cc0020);
 if(!show){
  RECT r={x+9,y+12,x+79,y+76};SetBkMode(dc,1);SetTextColor(dc,0x00ffffff);
  DrawTextW(dc,waitingSample?L"Please wait, generating preview":L"No preview",-1,&r,0x15);
 }
}
