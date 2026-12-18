#include "template.h"
#include "sprites.h"
#include "logo.h"
typedef unsigned short W;
typedef unsigned int U;
typedef unsigned long long UP;
typedef long long IP;
typedef void* H;
typedef struct {int l,t,r,b;} RECT;
typedef struct {U type,id,item,action,state;H window,dc;RECT rect;UP data;} DRAWITEM;
typedef struct {H hwnd; U message; UP wParam; IP lParam; U time; int x,y; U priv;} MSG;
typedef struct {H hdc; int erase; RECT rect; int restore,inc; unsigned char reserved[32];} PAINT;
typedef IP (*PROC)(H,U,UP,IP);
typedef struct {U style; PROC proc; int cls,win; H inst,icon,cursor,brush; const W *menu,*name;} WC;
typedef struct {U size; int width,height; unsigned short planes,bits; U compression,sizeImage; int xppm,yppm; U used,important;} BMI;
typedef struct {H owner,root; W *display; const W *title; U flags; H callback; IP param; int image;} BROWSE;
extern const W* GetCommandLineW(void);
extern H GetModuleHandleW(const W*);
extern unsigned short RegisterClassW(const WC*);
extern H CreateWindowExW(U,const W*,const W*,U,int,int,int,int,H,H,H,H);
extern IP DefWindowProcW(H,U,UP,IP);
extern int ShowWindow(H,int),UpdateWindow(H),GetMessageW(MSG*,H,U,U),TranslateMessage(const MSG*);
extern IP DispatchMessageW(const MSG*),SendMessageW(H,U,UP,IP);
extern void PostQuitMessage(int);
extern H LoadIconW(H,const W*);
extern H LoadCursorW(H,const W*),GetStockObject(int),BeginPaint(H,PAINT*),EndPaint(H,const PAINT*);
extern int SetWindowTextW(H,const W*),GetWindowTextW(H,W*,int),EnableWindow(H,int),InvalidateRect(H,const RECT*,int),AdjustWindowRectEx(RECT*,U,int,U);
extern int StretchDIBits(H,int,int,int,int,int,int,int,int,const void*,const BMI*,U,U);
extern int GetModuleFileNameW(H,W*,U),GetFileAttributesW(const W*),CreateDirectoryW(const W*,H);
extern H CreateFileW(const W*,U,U,H,U,U,H);
extern int WriteFile(H,const void*,U,U*,H),ReadFile(H,void*,U,U*,H),CloseHandle(H);
extern int GetPrivateProfileStringW(const W*,const W*,const W*,W*,U,const W*);
extern int WritePrivateProfileStringW(const W*,const W*,const W*,const W*);
extern int SHGetFolderPathW(H,int,H,U,W*),SHGetPathFromIDListW(H,W*);
extern H SHBrowseForFolderW(BROWSE*);
extern void CoTaskMemFree(H),ExitProcess(U),CoUninitialize(void);
extern int CoInitializeEx(H,U),IsDialogMessageW(H,MSG*);
extern H ShellExecuteW(H,const W*,const W*,const W*,const W*,int);
extern int MessageBoxW(H,const W*,const W*,U);
extern int GetSystemMetrics(int),SetBkMode(H,int);
static int len(const W*s){int n=0;while(s[n])n++;return n;}
static void copy(W*d,const W*s,int cap){int i=0;while(i<cap-1&&s[i]){d[i]=s[i];i++;}d[i]=0;}
static void cat(W*d,const W*s,int cap){int n=len(d);if(n<cap)copy(d+n,s,cap-n);}
static void ascii(W*d,const char*s,int cap){int i=0;while(i<cap-1&&s[i]){d[i]=(unsigned char)s[i];i++;}d[i]=0;}
void *memset(void*d,int v,UP n){unsigned char*p=d;while(n--)*p++=(unsigned char)v;return d;}
void *memcpy(void*d,const void*s,UP n){unsigned char*a=d;const unsigned char*b=s;while(n--)*a++=*b++;return d;}
#include "catalog.h"
#define COUNT(a) ((int)(sizeof(a)/sizeof((a)[0])))
static H filePopup,helpPopup,fileButton,helpButton;
static H mainwin,maincombo,subcombo,iconcombo,folderedit,genmain,tabwin;
static int uiCapture;
static int activeTab,genReady,pendingGenerate,launchingAutomatically,generatedFallback;
static H gensub,importsub;
static H importmain,importedit,importbrowse,importload,importdelete,importsample;
static W importPath[1024],loadedPath[1024];
static int imported,sampled,waitingSample,thumbLeft,thumbTop,thumbWidth,thumbHeight,traceValid,colorReady;
static unsigned char colorSprite[44*44*4];
static int preserveColor;
static unsigned char sourceThumb[88*88*4],sourceDisplay[88*88*4],sampleDisplay[88*88*4],importSprite[3872];
static void gentext(void);
static H inst;
static W folder[1024],ini[1024],exe[1024];
static unsigned char pixels[176*44*4],preview[176*44*4];
static int ready,initializing;
static void generate(void);
static void refreshgrid(int);
static void status(const W*);
static void aicontrols(void);
static int httprequest(const W*,const W*,const char*,int,char*,int);
static int pingollama(void);

#include "logging.c"
#include "custom.c"
#include "ollama-service.c"
static int sel(H h){return (int)SendMessageW(h,0x147,0,0);}
static void add(H h,const W*s){SendMessageW(h,0x143,0,(IP)s);}
static void setsel(H h,int i){SendMessageW(h,0x14e,i,0);}
static int visibleIds[COUNT(conceptNames)],visibleCount,allIcons;
static int iconindex(void){int i=sel(iconcombo);return i>=0&&i<visibleCount?visibleIds[i]:-1;}
static void fillicons(int preferred){
 int m=sel(maincombo),s=sel(subcombo);
 if(m<0||m>=COUNT(menus)||s<0||s>=menus[m].count)return;
 const Sub *sub=&menus[m].subs[s];SendMessageW(iconcombo,0x14b,0,0);
 visibleCount=0;int chosen=0;
 for(int i=0;i<(allIcons?COUNT(conceptNames):sub->count);i++){
  int id=allIcons?i:sub->icons[i];W w[80];ascii(w,conceptNames[id],80);
  visibleIds[visibleCount]=id;add(iconcombo,w);
  if(id==preferred)chosen=visibleCount;visibleCount++;
 }
 setsel(iconcombo,chosen);ready=0;refreshgrid(1);
}
static void auxsubs(void){
 int m=sel(maincombo),v=sel(subcombo);
 if(m<0||m>=COUNT(menus))return;
 H boxes[]={gensub,importsub};
 for(int j=0;j<2;j++)if(boxes[j]){
  SendMessageW(boxes[j],0x14b,0,0);
  for(int i=0;i<menus[m].count;i++)add(boxes[j],menus[m].subs[i].name);
  setsel(boxes[j],v>=0&&v<menus[m].count?v:0);
 }
}
static void subs(void){
 int m=sel(maincombo);if(m<0||m>=COUNT(menus))return;
 SendMessageW(subcombo,0x14b,0,0);
 for(int i=0;i<menus[m].count;i++)add(subcombo,menus[m].subs[i].name);
 setsel(subcombo,0);fillicons(menus[m].subs[0].icons[0]);auxsubs();
}
static void subchanged(void){
 int m=sel(maincombo),s=sel(subcombo);
 if(m>=0&&m<COUNT(menus)&&s>=0&&s<menus[m].count){fillicons(menus[m].subs[s].icons[0]);auxsubs();}
}
static void over(unsigned char*d,const unsigned char*s){
 int a=s[3],b=d[3],oa=a*255+b*(255-a);
 if(!oa){d[0]=d[1]=d[2]=d[3]=0;return;}
 for(int k=0;k<3;k++)d[k]=(unsigned char)((s[k]*a*255+d[k]*b*(255-a)+oa/2)/oa);
 d[3]=(unsigned char)((oa+127)/255);
}
/* Zoning shares a PSD layer. Its submenus use the standard R/C/I palettes. */
static const unsigned char *menuring(int m,int sub){
 if(m==1&&sub==1)return rings[5];
 if(m==1&&sub==2)return rings[6];
 return rings[menus[m].ring];
}
static void generate(void){
 int m=sel(activeTab==2?genmain:activeTab==1?importmain:maincombo),c=iconindex();
 if((activeTab==2&&!genReady)||(activeTab==1&&!sampled)){ready=0;InvalidateRect(mainwin,0,1);return;}
 if(m<0||m>=COUNT(menus)||(!activeTab&&(c<0||c>=COUNT(conceptNames))))return;
 const unsigned char *ring=menuring(m,sel(activeTab==2?gensub:activeTab==1?importsub:subcombo)),*sp=activeTab==2?customSprite:activeTab==1?importSprite:sprites[c];
 for(int y=0;y<44;y++)for(int x=0;x<176;x++){
  int p=(y*176+x)*4,cell=x/44,lx=x%44,spidx=(y*44+lx)*2;
  unsigned char*d=pixels+p;memcpy(d,background+p,4);
  unsigned char shadow[4]={14,22,42,sp[spidx+1]};
  unsigned char face[4]={247,248,250,sp[spidx]};
  if(cell==0){face[0]=145;face[1]=148;face[2]=157;}
  if(activeTab==1&&preserveColor){
   int opacity=0;
   for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
    int xx=lx-1+i,yy=y-2+j;
    if(xx>=0&&xx<44&&yy>=0&&yy<44)opacity+=colorSprite[(yy*44+xx)*4+3];
   }
   shadow[3]=(unsigned char)(opacity*72/900);
  }
  over(d,shadow);
  if(activeTab==1&&preserveColor){
   unsigned char col[4];memcpy(col,colorSprite+spidx/2*4,4);
   if(cell==0){int gray=(col[0]*77+col[1]*150+col[2]*29)/256;
    col[0]=col[1]=col[2]=(gray+145)/2;}
   over(d,col);
  }else over(d,face);
  over(d,ring+p);
  int bg=((x/4+y/4)&1)?62:48,a=d[3];
  preview[p]=(unsigned char)((d[2]*a+bg*(255-a)+127)/255);
  preview[p+1]=(unsigned char)((d[1]*a+bg*(255-a)+127)/255);
  preview[p+2]=(unsigned char)((d[0]*a+bg*(255-a)+127)/255);preview[p+3]=255;
 }
 ready=1;InvalidateRect(mainwin,0,0);
}
static U be32(unsigned char*p,U v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;return v;}
static U crc(const unsigned char*p,U n){U c=~0u;while(n--){c^=*p++;for(int j=0;j<8;j++)c=(c>>1)^((0u-(c&1))&0xedb88320u);}return ~c;}
static unsigned char png[32000],raw[31020],z[31040];
static int chunk(unsigned char *out,const char*type,const unsigned char*data,U n){
 be32(out,n);memcpy(out+4,type,4);if(n)memcpy(out+8,data,n);be32(out+8+n,crc(out+4,n+4));return (int)n+12;
}
static int encode(void){
 int r=0;for(int y=0;y<44;y++){raw[r++]=0;memcpy(raw+r,pixels+y*176*4,176*4);r+=176*4;}
 int q=0;z[q++]=0x78;z[q++]=0x01;z[q++]=1;z[q++]=r;z[q++]=r>>8;z[q++]=~r;z[q++]=(~r)>>8;
 memcpy(z+q,raw,r);q+=r;U a=1,b=0;for(int i=0;i<r;i++){a=(a+raw[i])%65521;b=(b+a)%65521;}be32(z+q,(b<<16)|a);q+=4;
 unsigned char ih[13]={0};be32(ih,176);be32(ih+4,44);ih[8]=8;ih[9]=6;
 const unsigned char sig[]={137,80,78,71,13,10,26,10};memcpy(png,sig,8);int n=8;
 n+=chunk(png+n,"IHDR",ih,13);n+=chunk(png+n,"IDAT",z,q);n+=chunk(png+n,"IEND",0,0);return n;
}
static void settings(void){
 GetModuleFileNameW(0,exe,1024);copy(ini,exe,1024);int n=len(ini);while(n&&ini[n-1]!='\\'&&ini[n-1]!='/')n--;ini[n]=0;cat(ini,L"settings.ini",1024);
 W docs[1024]={0};if(SHGetFolderPathW(0,5,0,0,docs)!=0){copy(docs,exe,1024);n=len(docs);while(n&&docs[n-1]!='\\')n--;docs[n]=0;}
 cat(docs,L"\\SC4 Icon Studio\\Icons",1024);
 GetPrivateProfileStringW(L"Settings",L"OutputFolder",docs,folder,1024,ini);
 copy(logpath,ini,1024);n=len(logpath);while(n&&logpath[n-1]!='\\')n--;logpath[n]=0;cat(logpath,L"SC4-Icon-Studio.log",1024);
 extern U GetPrivateProfileIntW(const W*,const W*,int,const W*);
 logEnabled=GetPrivateProfileIntW(L"Settings",L"EnableLog",1,ini)!=0;


}
static void persist(void){
 H f=CreateFileW(ini,0x40000000,1,0,1,0x80,0);
 if(f!=(H)(IP)-1){unsigned short bom=0xfeff;U n;WriteFile(f,&bom,2,&n,0);CloseHandle(f);}
 WritePrivateProfileStringW(L"Settings",L"OutputFolder",folder,ini);
 WritePrivateProfileStringW(L"Settings",L"EnableLog",logEnabled?L"1":L"0",ini);

}
static int dirs(W*p){
 W t[1024];copy(t,p,1024);int n=len(t);if(!n)return 0;
 int start=0;
 if(n>2&&t[0]=='\\'&&t[1]=='\\'){
  int k=2;while(k<n&&t[k]!='\\')k++;if(k==n)return 0;
  k++;while(k<n&&t[k]!='\\')k++;if(k==n)return GetFileAttributesW(t)!=-1;
  start=k+1;
 }
 for(int i=start;i<=n;i++)if(t[i]=='\\'||t[i]=='/'||!t[i]){
  if(i>0&&t[i-1]!=':'&&!(i==1&&(t[0]=='\\'||t[0]=='/'))){
   W ch=t[i];t[i]=0;CreateDirectoryW(t,0);int attr=GetFileAttributesW(t);t[i]=ch;if(attr==-1||!(attr&16))return 0;
  }
 }
 return 1;
}
static H dialogwin;
static void browse(void){
 static W display[1024],path[1024];BROWSE b={0};b.owner=dialogwin?dialogwin:mainwin;b.display=display;b.title=L"Choose the default PNG output folder";b.flags=0x41;
 H id=SHBrowseForFolderW(&b);if(id){if(SHGetPathFromIDListW(id,path))SetWindowTextW(folderedit,path);CoTaskMemFree(id);}
}
static void slug(W*d,const W*s,int cap){
 int n=len(d);int dash=0;for(int i=0;s[i]&&n<cap-1;i++){
  W c=s[i];if((c>='A'&&c<='Z')||(c>='a'&&c<='z')||(c>='0'&&c<='9')){d[n++]=c;dash=0;}
  else if(!dash&&n>0){d[n++]='-';dash=1;}
 }if(n&&d[n-1]=='-')n--;d[n]=0;
}
static void savepng(void){
 int m=sel(activeTab==2?genmain:activeTab==1?importmain:maincombo),s=sel(subcombo),c=iconindex();
 if(m<0||m>=COUNT(menus))return;
 if(activeTab==2&&(!genReady||dirty)){status(L"Generate the icon before saving.");return;}
 if(activeTab==1&&!sampled){status(L"Generate an import sample first.");return;}
 if(!activeTab&&(s<0||s>=menus[m].count||c<0||c>=COUNT(conceptNames)))return;
 if(!ready)generate();if(!ready)return;
 if(!dirs(folder)){logline("Output folder creation failed");status(L"Output folder unavailable.");MessageBoxW(mainwin,L"Cannot create or access the output folder.",L"Save failed",0x10);return;}
 persist();
 W base[256]={0},cn[80],path[1024],num[16];
 slug(base,menus[m].name,256);cat(base,L"-",256);
 if(activeTab&&s>=0&&s<menus[m].count){slug(base,menus[m].subs[s].name,256);cat(base,L"-",256);}
 if(activeTab==2){cat(base,L"Generated-",256);slug(base,customText,256);}
 else if(activeTab==1){
  const W *name=loadedPath;for(int i=0;loadedPath[i];i++)if(loadedPath[i]=='\\'||loadedPath[i]=='/')name=loadedPath+i+1;
  W stem[256];copy(stem,name,256);int n=len(stem);while(n&&stem[n-1]!='.')n--;if(n)stem[n-1]=0;
  cat(base,L"Imported-",256);slug(base,stem,256);
 }
 else {slug(base,menus[m].subs[s].name,256);cat(base,L"-",256);ascii(cn,conceptNames[c],80);slug(base,cn,256);}

 for(int i=1;i<10000;i++){
  copy(path,folder,1024);int n=len(path);if(n&&path[n-1]!='\\'&&path[n-1]!='/')cat(path,L"\\",1024);
  cat(path,base,1024);
  if(i>1){int v=i,k=0;W tmp[16];while(v){tmp[k++]=(W)('0'+v%10);v/=10;}num[0]='-';for(int j=0;j<k;j++)num[j+1]=tmp[k-j-1];num[k+1]=0;cat(path,num,1024);}
  cat(path,L".png",1024);if(GetFileAttributesW(path)==-1)break;
  if(i==9999){MessageBoxW(mainwin,L"Too many files with this name.",L"Save failed",0x10);return;}
 }
 H f=CreateFileW(path,0x40000000,0,0,1,0x80,0);if(f==(H)(IP)-1){logline("PNG file creation failed");status(L"PNG save failed.");MessageBoxW(mainwin,L"Cannot create the PNG file.",L"Save failed",0x10);return;}
 int size=encode();U written=0;int ok=WriteFile(f,png,size,&written,0);CloseHandle(f);
 if(!ok||written!=(U)size){logline("PNG write failed");status(L"PNG save failed.");MessageBoxW(mainwin,L"Could not write the complete PNG.",L"Save failed",0x10);return;}
 status(L"PNG saved successfully.");logline("PNG saved");
}
extern int DestroyWindow(H);
extern H CreateMenu(void),CreatePopupMenu(void),GetSysColorBrush(int),LoadImageW(H,const W*,U,int,int,U);
extern int AppendMenuW(H,U,UP,const W*),SetMenu(H,H),DestroyMenu(H),SetBkColor(H,U),SetFocus(H);
extern H CreateFontW(int,int,int,int,int,U,U,U,U,U,U,U,U,const W*); 
extern int DeleteObject(H);
static H tabfont,tabbuttons[3];
static unsigned char checker[176*44*4];
static H titlefont,appicon,generatebtn,allcheck,previewbtn,savebtn,settingsFolder,settingsLog,ollamaButton,ollamaInfo;
static H searchEdit,gridButtons[15],gridCount,gridPrev,gridNext,colorCheck,licenseLink,supportLink,linkfont;
static int gridReady,gridPage,gridMatches[COUNT(conceptNames)],gridN;
static int dialogKind,probing,managing;
static H eggwin,progresslabel,cancelbtn;
static UP generationStart;
extern UP SetTimer(H,UP,U,void*);
extern int KillTimer(H,UP);
static void updateprogress(void){
 if(!progresslabel)return;
 W text[96];copy(text,L"Generating",96);
 int attempt=__atomic_load_n(&vectorAttempt,__ATOMIC_ACQUIRE);
 if(attempt>1){cat(text,L" (retry ",96);cat(text,attempt==2?L"1)":L"2)",96);}
 UP seconds=(GetTickCount64()-generationStart)/1000;
 for(int i=0;i<1+(seconds%3);i++)cat(text,L".",96);
 cat(text,L"  ",96);
 int count=__atomic_load_n(&streamChars,__ATOMIC_ACQUIRE);
 W num[24],rev[24];int n=0,k=0;do{rev[k++]=(W)('0'+count%10);count/=10;}while(count);
 while(k)num[n++]=rev[--k];num[n]=0;cat(text,num,96);cat(text,L" characters received",96);
 SetWindowTextW(progresslabel,text);
}
static void cancelrequest(void){
 if(!busy||cancelled())return;
 __atomic_store_n(&cancelGeneration,1,__ATOMIC_RELEASE);
 if(progresslabel)SetWindowTextW(progresslabel,L"Cancelling request...");
 if(cancelbtn)EnableWindow(cancelbtn,0);
 status(L"Cancelling generation...");logline("Generation cancellation requested");
}

static W statusText[256],actionHistory[12][256];
static int actionCount;
static int scaleX(int),scaleY(int);
static void themeregister(H,int,int,int,int);
static void themelabelregister(H,U);
static void themecombo(H);
static void themelayout(void);
static void themedbutton(const DRAWITEM*,const W*,int);
static H themeBrush,editBrush,bodyfont,symbolfont,dialogfont,aboutfont;
static int dpi;
static H checkHandles[64];static int checkValues[64],checkN;
static int checkslot(H h){for(int i=0;i<checkN;i++)if(checkHandles[i]==h)return i;return -1;}
static IP themeSend(H h,U m,UP w,IP l){
 int i=checkslot(h);
 if(i>=0&&m==0xf0)return checkValues[i];
 if(i>=0&&m==0xf1){checkValues[i]=(int)w;InvalidateRect(h,0,1);return 0;}
 return SendMessageW(h,m,w,l);
}
#define SendMessageW themeSend
static void checkclick(H h){int i=checkslot(h);if(i>=0){checkValues[i]=!checkValues[i];InvalidateRect(h,0,1);}}
static H child(H parent,const W*cls,const W*txt,U style,int x,int y,int w,int h,int id){
 int x0=x,y0=y,w0=w,h0=h;U originalStyle=style;int islabel=parent==mainwin&&cls[0]=='S'&&cls[1]=='T'&&(style&15)!=3;
 int checkbox=cls[0]=='B'&&cls[1]=='U'&&(style&15)==3;
 if(parent==mainwin){x=scaleX(x);y=scaleY(y);w=scaleX(w);h=scaleY(h);}
 else {x=x*dpi/96;y=y*dpi/96;w=w*dpi/96;h=h*dpi/96;}
 if(cls[0]=='S'&&cls[1]=='T')style|=0x80;
 if(islabel)style=(style&~15u)|13;
 if(cls[0]=='C'&&cls[1]=='O'&&cls[2]=='M')style|=0x210;
 if(checkbox)style=(style&~15u)|11;
 if(cls[0]=='B'&&cls[1]=='U'&&((style&15)==0||(style&15)==1||(style&15)==11))style=(style&~15u)|11;
 H c=CreateWindowExW(0,cls,txt,0x50000000u|style,x,y,w,h,parent,(H)(IP)id,inst,0);
 if(c){if(cls[0]=='C'&&cls[1]=='O'&&cls[2]=='M')themecombo(c);if(checkbox&&checkN<64){checkHandles[checkN]=c;checkValues[checkN++]=0;}SendMessageW(c,0x30,(UP)(parent==mainwin?bodyfont:dialogfont),1);if(parent==mainwin){themeregister(c,x0,y0,w0,h0);if(islabel)themelabelregister(c,originalStyle);}}
 return c;
}
static H control(const W*cls,const W*txt,U style,int x,int y,int w,int h,int id){
 return child(mainwin,cls,txt,style,x,y,w,h,id);
}
static void status(const W*s){
 copy(statusText,s,256);
 for(int i=11;i>0;i--)copy(actionHistory[i],actionHistory[i-1],256);
 copy(actionHistory[0],s,256);if(actionCount<12)actionCount++;
 char message[512];if(WideCharToMultiByte(65001,0,s,-1,message,sizeof(message),0,0))logline(message);
 if(statuswin){SetWindowTextW(statuswin,statusText);InvalidateRect(statuswin,0,1);}
}
static void aicontrols(void){
 if(textedit)EnableWindow(textedit,!busy);
 if(generatebtn)EnableWindow(generatebtn,!starting&&!busy&&(aiReady||installed||running));
}
static void setright(void){
 W t[160];
 if(running){copy(t,L"Ollama ",160);cat(t,ollamaVersion,160);}
 else copy(t,installed?L"Ollama stopped":L"Ollama unavailable",160);
 cat(t,L" | v0.3.0, 18 Dec 2026",160);
 SetWindowTextW(previewbtn,t);InvalidateRect(previewbtn,0,1);
}
extern int DwmSetWindowAttribute(H,U,const void*,U);
static void darkframe(H h){
 int on=1;U caption=0x002b1506,txt=0x00fff8f4,edge=0x008e6132;
 DwmSetWindowAttribute(h,20,&on,sizeof(on));DwmSetWindowAttribute(h,35,&caption,sizeof(caption));
 DwmSetWindowAttribute(h,36,&txt,sizeof(txt));DwmSetWindowAttribute(h,34,&edge,sizeof(edge));
}
static H newdialog(int kind,const W*title,int cw,int ch){
 dialogKind=kind;U style=0x00c80000u;
 RECT r={0,0,cw*dpi/96,ch*dpi/96};AdjustWindowRectEx(&r,style,0,0);
 int w=r.r-r.l,h=r.b-r.t;
 H d=CreateWindowExW(0,L"SC4IconStudioDialog",title,style,(GetSystemMetrics(0)-w)/2,(GetSystemMetrics(1)-h)/2,w,h,mainwin,0,inst,0);
 if(!d){dialogKind=0;return 0;}dialogwin=d;darkframe(d);EnableWindow(mainwin,0);ShowWindow(d,1);UpdateWindow(d);return d;
}
extern int IsChild(H,H);
static void closedialog(void){
 H d=dialogwin;dialogwin=0;dialogKind=0;
 if(d){
  for(int i=0;i<checkN;){if(IsChild(d,checkHandles[i])){checkN--;checkHandles[i]=checkHandles[checkN];checkValues[i]=checkValues[checkN];}else i++;}
  DestroyWindow(d);
 }EnableWindow(mainwin,1);SetFocus(mainwin);
}
#include "psscripts.h"
static H managementProcess;
static U manageworker(void*unused){
 H process=managementProcess;WaitForSingleObject(process,0xffffffffu);CloseHandle(process);
 managementProcess=0;PostMessageW(mainwin,0x8006,0,0);return 0;
}
static void manageollama(void){
 if(managing)return;
 W command[8192];command[0]=0;copy(command,L"powershell.exe -NoProfile -EncodedCommand ",8192);
 W path[1024];int found=findollama(path);
 cat(command,found?updatePS:installPS,8192);
 STARTUP si={0};si.cb=sizeof(si);PROCESSINFO pi={0};
 if(!CreateProcessW(0,command,0,0,0,0x10,0,0,&si,&pi)){
  MessageBoxW(dialogwin,L"Could not open PowerShell.",L"Ollama",0x30);logline("PowerShell launch failed");return;
 }
 CloseHandle(pi.thread);managementProcess=pi.process;managing=1;
 H t=CreateThread(0,0,manageworker,0,0,0);
 if(t)CloseHandle(t);else {CloseHandle(pi.process);managementProcess=0;managing=0;}
 logline(found?"Ollama update PowerShell launched":"Ollama install PowerShell launched");
}
static void settingsdialog(void){
 H d=newdialog(1,L"Settings",540,272);if(!d)return;
 child(d,L"STATIC",L"Default PNG output folder",0,20,18,490,20,0);
 settingsFolder=child(d,L"EDIT",folder,0x00810080,20,42,402,26,301);
 folderedit=settingsFolder;child(d,L"BUTTON",L"Browse...",0x10000,432,41,88,28,302);
 child(d,L"STATIC",L"Ollama",0,20,88,490,20,0);
 W path[1024];int found=findollama(path);
 ollamaButton=child(d,L"BUTTON",found?L"Reinstall/Update Ollama":L"Install Ollama",0x10000,20,112,196,30,303);
 ollamaInfo=child(d,L"STATIC",found?L"Checks for updates, then offers reinstall.":L"Ollama is required for Generated and Imported Icons",0,226,115,300,38,0);
 child(d,L"STATIC",L"Enable log",0,20,165,100,20,0);
 settingsLog=child(d,L"BUTTON",L"",0x10000|3,120,162,28,24,305);
 SendMessageW(settingsLog,0xf1,logEnabled,0);
 child(d,L"BUTTON",L"Save",0x10001,332,224,88,30,306);
 child(d,L"BUTTON",L"Cancel",0x10000,430,224,90,30,307);
}
static void aboutdialog(void){
 H d=newdialog(2,L"About SC4 Icon Studio",370,286);if(!d)return;
 H ic=child(d,L"STATIC",L"",3,22,20,48,48,0);SendMessageW(ic,0x170,(UP)appicon,0);
 H title=child(d,L"STATIC",L"SC4 Icon Studio",0,82,13,280,42,0);SendMessageW(title,0x30,(UP)aboutfont,1);
 child(d,L"STATIC",L"Version 0.3.0  |  18 Dec 2026",0,84,56,220,22,0);
 child(d,L"STATIC",L"Create Maxis-inspired four-state menu icons",0,22,88,330,20,0);
 child(d,L"STATIC",L"Based on Panda's Circle Template",0,22,110,282,20,0);
 licenseLink=child(d,L"STATIC",L"License",0x100,22,138,64,22,311);
 supportLink=child(d,L"STATIC",L"Support",0x100,94,138,70,22,312);
 SendMessageW(licenseLink,0x30,(UP)linkfont,1);SendMessageW(supportLink,0x30,(UP)linkfont,1);
 child(d,L"STATIC",L"Developed by",0,22,174,260,20,0);
 child(d,L"BUTTON",L"OK",0x10001,260,248,88,28,308);
}
extern const unsigned char _binary_work_eggphotos_bin_start[];
#define EGG_W 873
#define EGG_H 617
static int eggIndex;
static UP eggRandom;
static const unsigned char *eggphoto(void){
 if(!eggRandom)eggRandom=GetTickCount64()|1;
 eggRandom^=eggRandom<<13;eggRandom^=eggRandom>>7;eggRandom^=eggRandom<<17;
 eggIndex=(int)(eggRandom%6);
 return _binary_work_eggphotos_bin_start+(UP)eggIndex*EGG_W*EGG_H*4;
}
static const unsigned char *currentEgg;
static void eggdialog(void){
 currentEgg=eggphoto();
 int w=EGG_W,h=EGG_H,sw=GetSystemMetrics(0),sh=GetSystemMetrics(1);
 if(w>sw||h>sh){while(w>sw||h>sh){w=w*9/10;h=h*9/10;}}
 eggwin=CreateWindowExW(0,L"SC4IconStudioDialog",L"",0x80000000u,(sw-w)/2,(sh-h)/2,w,h,dialogwin,0,inst,0);
 if(eggwin){EnableWindow(dialogwin,0);ShowWindow(eggwin,1);UpdateWindow(eggwin);}
}
static void closeegg(void){
 H e=eggwin;eggwin=0;if(e)DestroyWindow(e);if(dialogwin){EnableWindow(dialogwin,1);SetFocus(dialogwin);}
}
static void generatingdialog(void){
 H d=newdialog(3,L"Generating",340,124);if(!d)return;
 progresslabel=child(d,L"STATIC",L"Generating...please wait",0,20,18,300,22,0);
 child(d,L"STATIC",L"Ollama is preparing your icon.",0,20,43,300,22,0);
 cancelbtn=child(d,L"BUTTON",L"Cancel",0x10000,230,82,90,28,310);
 generationStart=GetTickCount64();SetTimer(d,1,500,0);updateprogress();
}
typedef struct {U a;W b,c;unsigned char d[8];} GUID;
static void addnum(W*,int,int);
extern H CreateSolidBrush(U),SelectObject(H,H);
extern int FillRect(H,const RECT*,H),DrawTextW(H,const W*,int,RECT*,U),SetTextColor(H,U);
static void fillcolor(H,RECT,U);
#include "theme.c"
typedef struct {
 U size;H owner,instance;const W*filter;W*custom;U maxCustom,index;
 W*file;U maxFile;W*title;U maxTitle;const W*dir,*caption;U flags;
 W fileOffset,extension;const W*defExt;IP data;H hook;const W*templ;void*reserved;U reserved2,flagsEx;
} OPENFILE;
extern int GetOpenFileNameW(OPENFILE*);
#include "support.c"
extern int SetTextColor(H,U);
static IP dialogproc(H h,U msg,UP wp,IP lp){
 if(msg==0x138||msg==0x135){SetBkMode((H)wp,1);SetTextColor((H)wp,TC_TEXT);
  if((H)lp==licenseLink||(H)lp==supportLink)SetTextColor((H)wp,TC_CYAN);
  return (IP)GetStockObject(5);
 }
 if(msg==0x133){SetTextColor((H)wp,TC_TEXT);SetBkColor((H)wp,TC_PANEL);return (IP)editBrush;}
 if(msg==0x2b&&lp){DRAWITEM*d=(DRAWITEM*)lp;if(d->type==3){drawcombo(d);return 1;}if(checkslot(d->window)>=0){drawcheckbox(d);return 1;}W label[160];GetWindowTextW(d->window,label,160);themedbutton(d,label,0);return 1;}
 if(msg==0x2c&&lp){((U*)lp)[4]=22*dpi/96;return 1;}
 if(h==eggwin&&eggwin){
  if(msg==0x201||msg==0x204||msg==0x207||msg==0x10){closeegg();return 0;}
  if(msg==0x0f){
   PAINT p;H dc=BeginPaint(h,&p);
   extern int GetClientRect(H,RECT*);RECT r={0};GetClientRect(h,&r);
   BMI bi={0};bi.size=40;bi.width=EGG_W;bi.height=-EGG_H;bi.planes=1;bi.bits=32;
   StretchDIBits(dc,0,0,r.r,r.b,0,0,EGG_W,EGG_H,currentEgg,&bi,0,0x00cc0020);EndPaint(h,&p);return 0;
  }
 }
 if(msg==0x201&&dialogKind==2&&h==dialogwin){
  int x=(int)(lp&65535),y=(int)((lp>>16)&65535);
  if(x>=22&&x<54&&y>=229&&y<244&&!eggwin){eggdialog();return 0;}
 }
 if(msg==0x113&&h==dialogwin&&dialogKind==3){if(!cancelled())updateprogress();return 0;}
 if(msg==0x111){
  if(((wp>>16)&65535)==0)checkclick((H)lp);
  int id=wp&65535;
  if(dialogKind==4){sfcommand(id,wp>>16);return 0;}
  if(id==311||id==312){ShellExecuteW(h,L"open",L"https://metrocitycentre.github.io/",0,0,1);return 0;}
  if(id==302)browse();
  if(id==303){manageollama();return 0;}
  if(id==306){
   W candidate[1024];GetWindowTextW(settingsFolder,candidate,1024);
   if(!len(candidate)){MessageBoxW(h,L"Choose an output folder.",L"Settings",0x30);return 0;}
   copy(folder,candidate,1024);
   logEnabled=SendMessageW(settingsLog,0xf0,0,0)==1;persist();if(logEnabled)prunelog();
   logline("Settings saved");closedialog();status(L"Settings saved.");return 0;
  }

  if(id==310&&dialogKind==3){cancelrequest();return 0;}
  if(id==307||id==308){closedialog();return 0;}
 }
 if(msg==0x10){if(dialogKind==4){sfshotclear();closedialog();return 0;}if(h==eggwin){closeegg();return 0;}if(dialogKind==3)cancelrequest();else closedialog();return 0;}
 if(msg==0x0f&&h==dialogwin){
  PAINT p;H dc=BeginPaint(h,&p);
  fillcolor(dc,(RECT){0,0,900*dpi/96,700*dpi/96},TC_BG);
  fillcolor(dc,(RECT){0,0,900*dpi/96,3*dpi/96},TC_BLUE);
  if(dialogKind==2){
   fillcolor(dc,(RECT){18*dpi/96,192*dpi/96,280*dpi/96,237*dpi/96},0x00e8d7c5);
   BMI bi={0};bi.size=40;bi.width=logoWidth;bi.height=-logoHeight;bi.planes=1;bi.bits=32;
   StretchDIBits(dc,23*dpi/96,198*dpi/96,250*dpi/96,32*dpi/96,0,0,logoWidth,logoHeight,logoPixels,&bi,0,0x00cc0020);
  }
  if(dialogKind==1)fillcolor(dc,(RECT){20*dpi/96,208*dpi/96,520*dpi/96,209*dpi/96},TC_EDGE);
  if(dialogKind==4)sfpaint(dc);
  EndPaint(h,&p);return 0;
 }
 return DefWindowProcW(h,msg,wp,lp);
}
static void gentext(void){
 if(busy||starting)return;
 GetWindowTextW(textedit,customText,256);
 int n=len(customText),nonspace=0;
 for(int i=0;i<n;i++)if(customText[i]!=' '&&customText[i]!='\t')nonspace=1;
 if(!nonspace||n>120){status(L"Enter an icon description up to 120 characters.");MessageBoxW(mainwin,L"Enter an icon description up to 120 characters.",L"Generate",0x40);return;}
 if(!aiReady){
  if(installed||running){pendingGenerate=1;startai();}
  else {status(L"Ollama is unavailable. Install it in Settings.");MessageBoxW(mainwin,L"Install Ollama in File > Settings, then pull llama3.2:3b.",L"Generate",0x30);}
  return;
 }
 WideCharToMultiByte(65001,0,customText,-1,requestText,sizeof(requestText),0,0);
 menuContext[0]=0;int m=sel(genmain),sub=sel(gensub);
 if(m>=0&&m<COUNT(menus)&&sub>=0&&sub<menus[m].count){
  W context[160];copy(context,menus[m].name,160);cat(context,L" / ",160);cat(context,menus[m].subs[sub].name,160);
  WideCharToMultiByte(65001,0,context,-1,menuContext,sizeof(menuContext),0,0);
 }
 __atomic_store_n(&cancelGeneration,0,__ATOMIC_RELEASE);__atomic_store_n(&vectorAttempt,1,__ATOMIC_RELEASE);busy=1;dirty=1;failure[0]=0;status(L"Generating with Ollama...");logline("Generation started");
 SetWindowTextW(generatebtn,L"Generating...please wait");EnableWindow(textedit,0);EnableWindow(generatebtn,0);
 generatingdialog();
 H t=CreateThread(0,0,aiworker,0,0,0);
 if(t){CloseHandle(t);return;}
 busy=0;if(dialogwin)closedialog();SetWindowTextW(generatebtn,L"Generate");aicontrols();
 status(L"Could not start generation.");logline("Generation worker creation failed");
 MessageBoxW(mainwin,L"Could not start generation.",L"Generate",0x30);
}
extern H CreateSolidBrush(U),SelectObject(H,H);
extern int FillRect(H,const RECT*,H),DrawTextW(H,const W*,int,RECT*,U),SetTextColor(H,U);
static void fillcolor(H dc,RECT r,U color){
 H brush=CreateSolidBrush(color);if(brush){FillRect(dc,&r,brush);DeleteObject(brush);}
}
static void drawtab(const DRAWITEM*d){
 const W*name=d->id==120?L"Choose an Icon":d->id==121?L"Import an Icon":L"Generate an Icon";
 themedbutton(d,name,d->id==(U)(120+activeTab));
}
#include "import.c"

static H pages[3][48];static int pageCounts[3];
static H pagecontrol(int page,const W*cls,const W*txt,U style,int x,int y,int w,int h,int id){
 H c=control(cls,txt,style,x,y,w,h,id);
 if(pageCounts[page]<48)pages[page][pageCounts[page]++]=c;
 return c;
}
#include "grid.c"
static int tabavailable(int page){return page==0||aiReady;}
static void switchpage(int page){
 if(page<0||page>2||!tabavailable(page))return;
 int m=sel(activeTab==2?genmain:activeTab==1?importmain:maincombo);
 activeTab=page;
 for(int j=0;j<3;j++)for(int i=0;i<pageCounts[j];i++)ShowWindow(pages[j][i],j==page?5:0);
 if(m>=0){setsel(genmain,m);setsel(importmain,m);if(sel(maincombo)!=m){setsel(maincombo,m);subs();}}
 for(int i=0;i<3;i++)InvalidateRect(tabbuttons[i],0,1);
 if(page==0)refreshgrid(0);
 InvalidateRect(mainwin,0,1);generate();EnableWindow(savebtn,!activeTab||(activeTab==1?sampled:(genReady&&!dirty)));
 status(page==2?L"Generate an icon.":page==1?L"Import an icon.":L"Predefined icons ready.");
}
static int fontPercent=100;
static void makefonts(void){
 aboutfont=CreateFontW(-24*dpi/96,0,0,0,700,0,0,0,1,0,0,5,0,L"Segoe UI");
 dialogfont=CreateFontW(-15*dpi/96,0,0,0,400,0,0,0,1,0,0,5,0,L"Segoe UI");
 symbolfont=CreateFontW(-19*dpi*fontPercent/9600,0,0,0,400,0,0,0,1,0,0,5,0,L"Segoe UI Symbol");
 bodyfont=CreateFontW(-15*dpi*fontPercent/9600,0,0,0,400,0,0,0,1,0,0,5,0,L"Segoe UI");
 tabfont=CreateFontW(-15*dpi*fontPercent/9600,0,0,0,700,0,0,0,1,0,0,5,0,L"Segoe UI");
 linkfont=CreateFontW(-12*dpi*fontPercent/9600,0,0,0,400,0,1,0,1,0,0,5,0,L"Segoe UI");
 titlefont=CreateFontW(-40*dpi*fontPercent/9600,0,0,0,700,0,0,0,1,0,0,5,0,L"Segoe UI");
}
static void refont(void){
 H old[]={symbolfont,bodyfont,tabfont,linkfont,titlefont},oldDialog=dialogfont,oldAbout=aboutfont;makefonts();if(oldDialog)DeleteObject(oldDialog);if(oldAbout)DeleteObject(oldAbout);
 H fresh[]={symbolfont,bodyfont,tabfont,linkfont,titlefont};
 for(int i=0;i<themedN;i++){
  H c=themed[i].hwnd,f=(H)SendMessageW(c,0x31,0,0);
  for(int j=0;j<5;j++)if(f==old[j]){SendMessageW(c,0x30,(UP)fresh[j],1);break;}
 }
 for(int i=0;i<5;i++)if(old[i])DeleteObject(old[i]);
}
static void fitfonts(void){
 RECT r;if(!mainwin||!GetClientRect(mainwin,&r)||r.r<1||r.b<1)return;
 int x=r.r*9600/(1200*dpi),y=r.b*9600/(820*dpi);
 int pct=x<y?x:y;if(pct>100)pct=100;if(pct<78)pct=78;
 if(pct!=fontPercent){fontPercent=pct;refont();}
}
static void changedpi(int next,const RECT *suggested){
 if(next<96||next==dpi)return;dpi=next;refont();
 if(suggested)SetWindowPos(mainwin,0,suggested->l,suggested->t,suggested->r-suggested->l,suggested->b-suggested->t,0x14);
 themelayout();fitfonts();
}
extern int TrackPopupMenu(H,U,int,int,int,H,const RECT*),GetWindowRect(H,RECT*);
extern int SetForegroundWindow(H);
static void popupmenu(int help){
 RECT r;if(!GetWindowRect(help?helpButton:fileButton,&r))return;
 SetForegroundWindow(mainwin);
 int id=TrackPopupMenu(help?helpPopup:filePopup,0x100|0x80,r.l,r.b,0,mainwin,0);
 if(id)SendMessageW(mainwin,0x111,id,0);
}
static void drawmenu(const DRAWITEM*d){
 RECT r=d->rect;fillcolor(d->dc,r,(d->state&1)?0x00682d08:TC_PANEL);
 H old=SelectObject(d->dc,bodyfont);SetBkMode(d->dc,1);SetTextColor(d->dc,(d->state&4)?TC_EDGE:TC_TEXT);
 r.l+=12;DrawTextW(d->dc,(const W*)d->data,-1,&r,0x8824);SelectObject(d->dc,old);
}
static IP wndproc(H h,U msg,UP wp,IP lp){
 if(msg==1){
  mainwin=h;darkframe(h);initializing=1;
  fileButton=control(L"BUTTON",L"File",0x10000,14,2,64,24,210);
  helpButton=control(L"BUTTON",L"Help",0x10000,80,2,64,24,211);
  H title=control(L"STATIC",L"SC4 Icon Studio",0,104,30,320,56,0);SendMessageW(title,0x30,(UP)titlefont,1);
  control(L"STATIC",L"Create Maxis-inspired four-state menu icons",2,870,35,305,22,0);
  control(L"STATIC",L"Based on Panda's Circle Template",2,870,58,305,22,0);
  control(L"BUTTON",L"Settings",0x10000,14,218,178,42,201);
  control(L"BUTTON",L"Report a Problem",0x10000,14,268,178,42,206);
  control(L"BUTTON",L"About",0x10000,14,318,178,42,203);
  control(L"STATIC",L"SC4 Icon Studio",1,10,755,186,19,0);
  control(L"STATIC",L"v0.3.0",1,10,773,186,15,0);
  tabbuttons[0]=control(L"BUTTON",L"Choose an Icon",0x10000|0x0b,216,140,323,42,120);
  tabbuttons[1]=control(L"BUTTON",L"Import an Icon",0x10000|0x0b,541,140,323,42,121);
  tabbuttons[2]=control(L"BUTTON",L"Generate an Icon",0x10000|0x0b,866,140,320,42,122);
  EnableWindow(tabbuttons[1],0);EnableWindow(tabbuttons[2],0);
  for(int y=0;y<44;y++)for(int x=0;x<176;x++){
   int p=(y*176+x)*4,b=((x/4+y/4)&1)?62:48;
   checker[p]=checker[p+1]=checker[p+2]=(unsigned char)b;checker[p+3]=255;
  }
  pagecontrol(0,L"STATIC",L"Main menu",0,236,196,445,20,0);
  maincombo=pagecontrol(0,L"COMBOBOX",L"",0x00210003,236,220,451,220,101);
  pagecontrol(0,L"STATIC",L"Submenu",0,710,196,452,20,0);
  subcombo=pagecontrol(0,L"COMBOBOX",L"",0x00210003,710,220,452,220,102);
  pagecontrol(0,L"STATIC",L"Icon Types",0,236,250,445,20,0);
  iconcombo=pagecontrol(0,L"COMBOBOX",L"",0x00210003,236,273,926,220,103);
  pagecontrol(0,L"STATIC",L"Search icon types",0,236,302,250,19,0);
  searchEdit=pagecontrol(0,L"EDIT",L"",0x00810080,236,323,275,27,130);
  pagecontrol(0,L"BUTTON",L"×",0x10000,512,323,28,27,134);
  allcheck=pagecontrol(0,L"BUTTON",L"Show All Icon Types",0x10000|3,548,324,190,25,112);
  gridCount=pagecontrol(0,L"STATIC",L"",2,740,324,205,24,0);
  gridPrev=pagecontrol(0,L"BUTTON",L"Previous",0x10000,951,322,103,29,131);
  gridNext=pagecontrol(0,L"BUTTON",L"Next",0x10000,1059,322,103,29,132);
  for(int i=0;i<15;i++)gridButtons[i]=pagecontrol(0,L"BUTTON",L"",0x10000|0x0b,236+(i%5)*186,358+(i/5)*57,181,52,400+i);
  gridReady=1;themeinitips();
  pagecontrol(2,L"STATIC",L"Select the Main Menu template",0,236,198,445,20,0);
  genmain=pagecontrol(2,L"COMBOBOX",L"",0x00210003,236,221,451,220,113);
  pagecontrol(2,L"STATIC",L"Submenu",0,710,198,452,20,0);
  gensub=pagecontrol(2,L"COMBOBOX",L"",0x00210003,710,221,452,220,135);
  pagecontrol(2,L"STATIC",L"Generative Text",0,236,255,926,20,0);
  textedit=pagecontrol(2,L"EDIT",L"",0x00810080,236,279,926,34,109);
  SendMessageW(textedit,0xc5,120,0);
  generatebtn=pagecontrol(2,L"BUTTON",L"Generate",0x10000,236,322,230,36,110);
  pagecontrol(2,L"STATIC",L"Prompt tips",0,236,377,926,22,0);
  pagecontrol(2,L"STATIC",L"• Describe a simple, recognizable object.\n• Use 3–4 clear keywords and select the matching menu and submenu.\n• Avoid specific landmarks and tiny details. Generate again for another variation.",0,236,402,926,100,0);
  pagecontrol(1,L"STATIC",L"Select the Main Menu template",0,236,198,445,20,0);
  importmain=pagecontrol(1,L"COMBOBOX",L"",0x00210003,236,221,451,220,114);
  pagecontrol(1,L"STATIC",L"Submenu",0,710,198,452,20,0);
  importsub=pagecontrol(1,L"COMBOBOX",L"",0x00210003,710,221,452,220,136);
  pagecontrol(1,L"STATIC",L"Image file (JPG, GIF or PNG)",0,236,254,680,20,0);
  importedit=pagecontrol(1,L"EDIT",L"",0x00810080|0x800,236,278,650,30,115);
  importbrowse=pagecontrol(1,L"BUTTON",L"Browse...",0x10000,893,278,130,30,116);
  importload=pagecontrol(1,L"BUTTON",L"Import",0x10000,236,320,120,34,117);
  importdelete=pagecontrol(1,L"BUTTON",L"Delete",0x10000,362,320,120,34,118);
  importsample=pagecontrol(1,L"BUTTON",L"Trace image",0x10000,488,320,145,34,119);
  EnableWindow(importdelete,0);EnableWindow(importsample,0);
  colorCheck=pagecontrol(1,L"BUTTON",L"Keep imported colours",0x10000|3,236,361,310,26,126);
  pagecontrol(1,L"STATIC",L"Original",1,727,316,125,20,0);
  pagecontrol(1,L"STATIC",L"Processed",1,904,316,125,20,0);
  pagecontrol(1,L"STATIC",L"Import tips",0,236,402,460,20,0);
  pagecontrol(1,L"STATIC",L"• Prefer a simple silhouette.\n• Use a transparent background.\n• High contrast helps tracing.",0,236,426,455,90,0);
  for(int j=1;j<3;j++)for(int i=0;i<pageCounts[j];i++)ShowWindow(pages[j][i],0);
  control(L"BUTTON",L"Refresh preview",0x10000,941,579,224,42,104);
  savebtn=control(L"BUTTON",L"Save PNG",0x10000,941,630,224,42,105);
  control(L"BUTTON",L"Open Output Folder",0x10000,941,681,224,42,106);
  const W*labels[]={L"Disabled",L"Normal",L"Active",L"Highlighted"};
  for(int i=0;i<4;i++)control(L"STATIC",labels[i],1,234+172*i,742,172,18,0);
  statuswin=control(L"STATIC",L"Starting...",0,24,794,650,22,0);
  previewbtn=control(L"STATIC",L"",2,725,794,451,22,0);
  for(int i=0;i<COUNT(menus);i++){add(maincombo,menus[i].name);add(genmain,menus[i].name);add(importmain,menus[i].name);}
  setsel(maincombo,0);setsel(genmain,0);setsel(importmain,0);subs();initializing=0;generate();aicontrols();
  logline("Application window initialized");
  if(uiCapture){aiReady=installed=running=1;copy(ollamaVersion,L"UI test fixture",COUNT(ollamaVersion));setright();EnableWindow(tabbuttons[1],1);EnableWindow(tabbuttons[2],1);status(L"READY | UI test fixture");return 0;}
  status(L"Checking Ollama installation...");
  probing=1;H t=CreateThread(0,0,startworker,0,0,0);if(t)CloseHandle(t);else {probing=0;status(L"Could not check Ollama.");}
  return 0;
 }
 if(msg==0x111&&!initializing){
  if(((wp>>16)&65535)==0)checkclick((H)lp);
  int id=wp&65535,notify=(wp>>16)&65535;
  if(id>=120&&id<=122){
   switchpage(id-120);return 0;
  }
  if(id==210||id==211){popupmenu(id==211);return 0;}
  if(id==201){settingsdialog();return 0;}
  if(id==202){SendMessageW(h,0x10,0,0);return 0;}
  if(id==203){aboutdialog();return 0;}
  if(id==205){ShellExecuteW(h,L"open",L"https://metrocitycentre.github.io/",0,0,1);return 0;}
  if(id==206){supportdialog();return 0;}
  if(id==101&&notify==1){setsel(genmain,sel(maincombo));setsel(importmain,sel(maincombo));subs();generate();status(L"Preview updated.");}
  if(id==102&&notify==1){subchanged();generate();status(L"Preview updated.");}
  if(id==103&&notify==1){refreshgrid(1);generate();EnableWindow(savebtn,1);status(L"Preview updated.");}
  if(id==134){SetWindowTextW(searchEdit,L"");SetFocus(searchEdit);refreshgrid(1);return 0;}
  if(id==130&&notify==0x300){refreshgrid(1);return 0;}
  if(id==131||id==132){gridPage+=id==131?-1:1;refreshgrid(0);return 0;}
  if(id>=400&&id<415){selectgrid(id-400);return 0;}
  if((id==114||id==113)&&notify==1){
   int m=sel(id==114?importmain:genmain);setsel(maincombo,m);setsel(genmain,m);setsel(importmain,m);
   subs();generate();status(L"Main menu updated.");return 0;
  }
  if((id==135||id==136)&&notify==1){
   setsel(subcombo,sel(id==135?gensub:importsub));subchanged();generate();status(L"Submenu updated.");return 0;
  }
  if(id==109&&notify==0x300&&!initializing){dirty=1;EnableWindow(savebtn,0);}
  if(id==110&&notify==0)gentext();
  if(id==116){pickimage();}
  if(id==117){if(loadimage()){EnableWindow(importdelete,1);EnableWindow(importsample,1);generate();EnableWindow(savebtn,0);}}
  if(id==118){clearimport();EnableWindow(importdelete,0);EnableWindow(importsample,0);generate();EnableWindow(savebtn,0);status(L"Imported image cleared.");}
  if(id==126){
   preserveColor=SendMessageW(colorCheck,0xf0,0,0)==1;
   if(imported&&(colorReady||traceValid)){
    sampled=preserveColor?colorReady:traceValid;generate();EnableWindow(savebtn,sampled);
    status(sampled?L"Import colour option updated.":L"No vector trace available.");
   }return 0;
  }
  if(id==119&&imported){
   waitingSample=1;InvalidateRect(mainwin,0,1);UpdateWindow(mainwin);
   if(vectorizeimage()){generate();EnableWindow(savebtn,1);status(preserveColor?L"Imported colours ready.":L"Vector trace ready.");}
   else {waitingSample=0;sampled=0;EnableWindow(savebtn,0);InvalidateRect(mainwin,0,1);
    status(L"Could not trace this image.");MessageBoxW(h,L"No usable outline was found. Try a higher-contrast image.",L"Import",0x30);}

  }
  if(id==112&&notify==0){
   int old=iconindex();allIcons=SendMessageW(allcheck,0xf0,0,0)==1;

   fillicons(old);generate();status(L"Preview updated.");
  }
  if(id==104){if(activeTab==2&&(!genReady||dirty)){status(L"Generate the icon first.");}else{generate();status(L"Preview refreshed.");logline("Preview refreshed");}}
  if(id==105){savepng();}
  if(id==106){if(dirs(folder)){ShellExecuteW(h,L"open",folder,0,0,1);status(L"Opened output folder.");}else MessageBoxW(h,L"Cannot access the output folder.",L"Folder",0x10);}
  return 0;
 }
 if(msg==0x2b&&lp){DRAWITEM*d=(DRAWITEM*)lp;if(d->type==1){drawmenu(d);return 1;}if(d->type==5){drawlabel(d);return 1;}if(d->type==3){drawcombo(d);return 1;}if(checkslot(d->window)>=0){drawcheckbox(d);return 1;}if(d->id>=120&&d->id<=122){drawtab(d);return 1;}
  if(d->id>=400&&d->id<415){drawgrid(d);return 1;}
  W label[160];GetWindowTextW(d->window,label,160);themedbutton(d,label,0);return 1;}
 if(msg==0x138||msg==0x135){SetBkMode((H)wp,1);SetTextColor((H)wp,TC_TEXT);return (IP)GetStockObject(5);}
 if(msg==0x133){SetTextColor((H)wp,TC_TEXT);SetBkColor((H)wp,0x0040200a);return (IP)editBrush;}
 if(msg==0x2c&&lp){((U*)lp)[4]=22*dpi/96;return 1;}
 if(msg==0x2e0){changedpi(wp&65535,(RECT*)lp);return 0;}
 if(msg==5){themelayout();fitfonts();return 0;}
 if(msg==0x2e){ /* WM_GETMINMAXINFO */
  typedef struct {int a[6],minx,miny,trackx,tracky;} MMI;
  MMI*m=(MMI*)lp;m->trackx=1000*dpi/96;m->tracky=700*dpi/96;return 0;
 }
 
 if(msg==0x8006){
  managing=0;probing=1;H t=CreateThread(0,0,startworker,0,0,0);
  if(t)CloseHandle(t);else probing=0;return 0;
 }
 if(msg==0x8003){
  probing=0;setright();aicontrols();
  if(dialogwin&&dialogKind==1&&ollamaButton){
   SetWindowTextW(ollamaButton,installed?L"Reinstall/Update Ollama":L"Install Ollama");
   SetWindowTextW(ollamaInfo,installed?L"Checks for updates, then offers reinstall.":L"Ollama is required for Generated and Imported Icons");
  }
  EnableWindow(tabbuttons[1],aiReady);EnableWindow(tabbuttons[2],aiReady);
  InvalidateRect(tabbuttons[1],0,1);InvalidateRect(tabbuttons[2],0,1);logline(running?"Ollama running":installed?"Ollama installed, not running":"Ollama not found");
  status(running?L"Ollama connected. Loading model...":installed?L"Starting Ollama...":L"Ollama not installed. Use File > Settings.");
  if(installed||running){launchingAutomatically=1;startai();aicontrols();}
  return 0;
 }
 if(msg==0x8002){
  aistartresult((IP)wp);aicontrols();setright();
  EnableWindow(tabbuttons[1],aiReady);EnableWindow(tabbuttons[2],aiReady);
  InvalidateRect(tabbuttons[1],0,1);InvalidateRect(tabbuttons[2],0,1);
  int go=pendingGenerate&&aiReady&&activeTab==2;pendingGenerate=launchingAutomatically=0;
  if(go)gentext();return 0;
 }
 if(msg==0x8004){if(busy&&dialogKind==3&&!cancelled())updateprogress();return 0;}
 if(msg==0x8001){
  int wasCancelled=cancelled();
  if(dialogwin&&dialogKind==3)KillTimer(dialogwin,1);
  progresslabel=cancelbtn=0;
  busy=0;if(dialogwin&&dialogKind==3)closedialog();
  SetWindowTextW(generatebtn,L"Generate");aicontrols();EnableWindow(savebtn,!activeTab||(activeTab==1?sampled:(genReady&&!dirty)));
  if(wasCancelled){status(L"Generation cancelled.");logline("Generation cancelled");}
  else if(wp){genReady=1;dirty=0;generate();status(generatedFallback?L"Preview generated using closest built-in plan.":L"Preview generated.");logline("Generation completed");}
  else {status(L"Generation failed.");MessageBoxW(h,failure[0]?failure:L"Generation failed. See the log.",L"Generate",0x30);}
  return 0;
 }
 if(msg==0x0f){
  PAINT p;H dc=BeginPaint(h,&p);
  themebackground(dc);
  BMI bi={0};bi.size=40;bi.width=176;bi.height=-44;bi.planes=1;bi.bits=32;
  StretchDIBits(dc,234,569,688,172,0,0,176,44,ready?preview:checker,&bi,0,0x00cc0020);
  if(activeTab==1){drawcircle(dc,742,345,sourceThumb,imported);drawcircle(dc,919,345,sampleDisplay,sampled&&traceValid);}
  EndPaint(h,&p);return 0;
 }
 if(msg==0x10){if(starting||busy||probing||managing){status(L"Please wait for the current operation.");return 0;}logline("Application closing");if(!uiCapture){stopai();persist();}return DefWindowProcW(h,msg,wp,lp);}
 if(msg==2){PostQuitMessage(0);return 0;}
 return DefWindowProcW(h,msg,wp,lp);
}
typedef struct {U size,classes;} ICC;
extern int InitCommonControlsEx(const ICC*);
void entry(void){

 const W*cmd=GetCommandLineW();const W*flag=L"--ui-capture";
 for(int i=0;cmd[i];i++){int j=0;while(flag[j]&&cmd[i+j]==flag[j])j++;if(!flag[j])uiCapture=1;}
 SetProcessDpiAwarenessContext((H)(IP)-4);dpi=GetDpiForSystem();if(dpi<96)dpi=96;
 clientW=1200*dpi/96;clientH=820*dpi/96;
 themeBrush=CreateSolidBrush(0x002b1506);editBrush=CreateSolidBrush(0x0040200a);
 ICC icc={sizeof(ICC),0xff};InitCommonControlsEx(&icc);
 GPSTART gp={1,0,0,0};GdiplusStartup(&gpToken,&gp,0);
 CoInitializeEx(0,2);inst=GetModuleHandleW(0);settings();if(logEnabled){prunelog();logline("SC4 Icon Studio v0.3.0 starting");}
 appicon=LoadImageW(inst,(const W*)(UP)1,1,48,48,0);
 makefonts();
 WC wc={0};wc.style=3;wc.proc=dialogproc;wc.inst=inst;wc.icon=LoadIconW(inst,(const W*)(UP)1);wc.cursor=LoadCursorW(0,(const W*)(UP)32512);wc.brush=themeBrush;wc.name=L"SC4IconStudioDialog";
 if(!RegisterClassW(&wc))ExitProcess(1);
 wc.proc=wndproc;wc.name=L"SC4IconStudioWindow";if(!RegisterClassW(&wc))ExitProcess(1);
 filePopup=CreatePopupMenu();helpPopup=CreatePopupMenu();
 AppendMenuW(filePopup,0x100,201,L"Settings");AppendMenuW(filePopup,0x800,0,0);AppendMenuW(filePopup,0x100,202,L"Exit");
 AppendMenuW(helpPopup,0x100,205,L"Support");AppendMenuW(helpPopup,0x100,206,L"Report a Problem");AppendMenuW(helpPopup,0x800,0,0);AppendMenuW(helpPopup,0x100,203,L"About");AppendMenuW(helpPopup,0x101,204,L"Check for Update");
 U style=0x00cf0000u|0x02000000u;RECT r={0,0,clientW,clientH};AdjustWindowRectEx(&r,style,0,0);
 int w=r.r-r.l,h=r.b-r.t;
 if(w>GetSystemMetrics(0)*96/100)w=GetSystemMetrics(0)*96/100;if(h>GetSystemMetrics(1)*92/100)h=GetSystemMetrics(1)*92/100;
 H win=CreateWindowExW(0,wc.name,L"SC4 Icon Studio",style,(GetSystemMetrics(0)-w)/2,(GetSystemMetrics(1)-h)/2,w,h,0,0,inst,0);
 if(!win)ExitProcess(2);ShowWindow(win,1);UpdateWindow(win);
 MSG msg;while(GetMessageW(&msg,0,0,0)>0){H target=eggwin?eggwin:dialogwin?dialogwin:win;if(!IsDialogMessageW(target,&msg)){TranslateMessage(&msg);DispatchMessageW(&msg);}}
 if(filePopup)DestroyMenu(filePopup);if(helpPopup)DestroyMenu(helpPopup);if(aboutfont)DeleteObject(aboutfont);if(dialogfont)DeleteObject(dialogfont);if(symbolfont)DeleteObject(symbolfont);if(bodyfont)DeleteObject(bodyfont);if(themeBrush)DeleteObject(themeBrush);if(editBrush)DeleteObject(editBrush);if(linkfont)DeleteObject(linkfont);if(tabfont)DeleteObject(tabfont);if(titlefont)DeleteObject(titlefont);if(gpToken)GdiplusShutdown(gpToken);CoUninitialize();ExitProcess(0);
}
