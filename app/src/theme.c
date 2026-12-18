/* Metropolitan Theme. Main-window geometry is expressed in 1200 × 820
   design units. The artwork and controls share the same transform. */
extern int SetWindowPos(H,H,int,int,int,int,U),GetClientRect(H,RECT*);
extern int SetMapMode(H,int),SetWindowExtEx(H,int,int,H),SetViewportExtEx(H,int,int,H);
extern H CreatePen(int,int,U);
extern int RoundRect(H,int,int,int,int,int,int),DrawIconEx(H,int,int,H,int,int,U,H,U);
extern U GetDpiForSystem(void);
extern int SetProcessDpiAwarenessContext(H);
extern const unsigned char _binary_work_metropolitan_bin_start[];
typedef struct {H hwnd;int x,y,w,h;} ThemeControl;
static ThemeControl themed[160];static int themedN,clientW=1200,clientH=820;
static int scaleX(int x){return x*clientW/1200;}
static int scaleY(int y){return y*clientH/820;}
static void themeregister(H c,int x,int y,int w,int h){
 if(themedN<COUNT(themed)&&c)themed[themedN++]=(ThemeControl){c,x,y,w,h};
}
static void themelayout(void){
 RECT r;if(!mainwin||!GetClientRect(mainwin,&r)||r.r<1||r.b<1)return;
 clientW=r.r;clientH=r.b;
 for(int i=0;i<themedN;i++){
  ThemeControl c=themed[i];
  SetWindowPos(c.hwnd,0,scaleX(c.x),scaleY(c.y),scaleX(c.w),scaleY(c.h),0x14);
 }
 InvalidateRect(mainwin,0,1);
}
/* Win32 COLORREF uses BGR ordering. */
#define TC_BG 0x002b1506
#define TC_PANEL 0x0040200a
#define TC_TEXT 0x00fff8f4
#define TC_MUTED 0x00ddc9b6
#define TC_EDGE 0x008e6132
#define TC_BLUE 0x00ff8c00
#define TC_CYAN 0x00ffc819
static U blendcolor(U a,U b,int n,int total){
 U out=0;for(int k=0;k<3;k++){int x=(a>>(8*k))&255,y=(b>>(8*k))&255;out|=(U)(x+(y-x)*n/total)<<(8*k);}return out;
}
static void themedbutton(const DRAWITEM*d,const W*label,int selected){
 RECT r=d->rect;H dc=d->dc;
 int disabled=(d->state&4)!=0,hot=(d->state&0x40)!=0,pressed=(d->state&1)!=0;
 U edge=disabled?0x00604c39:selected||hot?TC_CYAN:TC_EDGE;
 U top=disabled?0x00362416:selected?0x00a35a09:0x0060381b;
 U bottom=disabled?TC_PANEL:selected?0x00682d08:0x00311a0b;
 fillcolor(dc,r,TC_PANEL);
 H pen=CreatePen(0,1,edge),brush=CreateSolidBrush(bottom);
 H op=SelectObject(dc,pen),ob=SelectObject(dc,brush);
 RoundRect(dc,r.l+1,r.t+1,r.r-1,r.b-1,10,10);
 SelectObject(dc,ob);SelectObject(dc,op);DeleteObject(brush);DeleteObject(pen);
 for(int y=r.t+5;y<r.b-5;y++){
  int n=(y-r.t-5)*100/(r.b-r.t-10>0?r.b-r.t-10:1);
  RECT line={r.l+3,y,r.r-3,y+1};fillcolor(dc,line,blendcolor(pressed?bottom:top,pressed?top:bottom,n,100));
 }
 int sidebar=d->id==201||d->id==203||d->id==206;
 if(sidebar){
  const W *glyph=d->id==201?L"⚙":d->id==203?L"ⓘ":L"✉";
  RECT g={r.l+10,r.t,r.l+35,r.b};H prev=SelectObject(dc,symbolfont);
  SetBkMode(dc,1);SetTextColor(dc,TC_CYAN);DrawTextW(dc,glyph,-1,&g,0x25);SelectObject(dc,prev);
 }
 RECT t={r.l+(sidebar?38:5),r.t,r.r-5,r.b};
 H f=(H)SendMessageW(d->window,0x31,0,0);
 H old=SelectObject(dc,selected?tabfont:f?f:bodyfont);
 SetBkMode(dc,1);SetTextColor(dc,disabled?0x00998776:TC_TEXT);
 DrawTextW(dc,label,-1,&t,sidebar?0x8824:0x8825);
 if(d->state&0x10){extern int DrawFocusRect(H,const RECT*);RECT f={r.l+4,r.t+3,r.r-4,r.b-3};DrawFocusRect(dc,&f);}
 SelectObject(dc,old);
}
static H labelHandles[160];static U labelStyles[160];static int labelN;
static void themelabelregister(H c,U style){
 if(labelN<160){labelHandles[labelN]=c;labelStyles[labelN++]=style;}
}
static void drawlabel(const DRAWITEM*d){
 int k=0;while(k<labelN&&labelHandles[k]!=d->window)k++;
 U style=k<labelN?labelStyles[k]:0;ThemeControl c={0};
 for(int i=0;i<themedN;i++)if(themed[i].hwnd==d->window){c=themed[i];break;}
 H dc=d->dc;RECT r=d->rect;
 BMI bi={0};bi.size=40;bi.width=1200;bi.height=-820;bi.planes=1;bi.bits=32;
 StretchDIBits(dc,-scaleX(c.x),-scaleY(c.y),clientW,clientH,0,0,1200,820,_binary_work_metropolitan_bin_start,&bi,0,0x00cc0020);
 W text[1200];GetWindowTextW(d->window,text,1200);
 H f=(H)SendMessageW(d->window,0x31,0,0),old=SelectObject(dc,f?f:bodyfont);
 SetBkMode(dc,1);SetTextColor(dc,TC_TEXT);
 U align=(style&15)==1?1:(style&15)==2?2:0;
 int multi=0;for(int i=0;text[i];i++)if(text[i]=='\n')multi=1;
 DrawTextW(dc,text,-1,&r,align|0x800|(multi?0x10:0x24));SelectObject(dc,old);
}
/* The native combo retains keyboard and dropdown behavior. Paint its closed
   arrow and border after the native control has drawn its contents. */
extern H GetDC(H);
extern int ReleaseDC(H,H);
typedef IP (*SUBPROC)(H,U,UP,IP,UP,UP);
extern int SetWindowSubclass(H,SUBPROC,UP,UP);
extern IP DefSubclassProc(H,U,UP,IP);
extern int RemoveWindowSubclass(H,SUBPROC,UP);
static IP comboproc(H h,U msg,UP wp,IP lp,UP id,UP data){
 IP result=DefSubclassProc(h,msg,wp,lp);
 if(msg==0x82){RemoveWindowSubclass(h,comboproc,id);return result;}
 if(msg==0x0f||msg==7||msg==8||msg==0x0a){
  RECT r;if(!GetClientRect(h,&r))return result;
  H dc=GetDC(h);if(!dc)return result;
  int w=22*dpi/96;RECT a={r.r-w,1,r.r-1,r.b-1};
  fillcolor(dc,a,0x0060381b);
  H f=SelectObject(dc,symbolfont);SetBkMode(dc,1);SetTextColor(dc,TC_CYAN);
  DrawTextW(dc,L"▾",-1,&a,0x25);SelectObject(dc,f);
  U edge=TC_EDGE;
  fillcolor(dc,(RECT){0,0,r.r,1},edge);fillcolor(dc,(RECT){0,r.b-1,r.r,r.b},edge);
  fillcolor(dc,(RECT){0,0,1,r.b},edge);fillcolor(dc,(RECT){r.r-1,0,r.r,r.b},edge);
  ReleaseDC(h,dc);
 }
 return result;
}
static void themecombo(H h){SetWindowSubclass(h,comboproc,1,0);}
static void drawcheckbox(const DRAWITEM*d){
 RECT r=d->rect;H dc=d->dc;int i=checkslot(d->window);
 int size=(r.b-r.t)-6;if(size>22*dpi/96)size=22*dpi/96;
 RECT box={r.l+2,r.t+(r.b-r.t-size)/2,r.l+2+size,r.t+(r.b-r.t+size)/2};
 fillcolor(dc,box,i>=0&&checkValues[i]?0x00703908:TC_PANEL);
 H pen=CreatePen(0,1,TC_CYAN),brush=CreateSolidBrush(i>=0&&checkValues[i]?0x00703908:TC_PANEL);
 H op=SelectObject(dc,pen),ob=SelectObject(dc,brush);
 RoundRect(dc,box.l,box.t,box.r,box.b,4,4);SelectObject(dc,ob);SelectObject(dc,op);DeleteObject(brush);DeleteObject(pen);
 SetBkMode(dc,1);SetTextColor(dc,TC_TEXT);
 if(i>=0&&checkValues[i]){H old=SelectObject(dc,symbolfont);DrawTextW(dc,L"✓",-1,&box,0x25);SelectObject(dc,old);}
 W label[160];GetWindowTextW(d->window,label,160);
 RECT text={box.r+6,r.t,r.r,r.b};DrawTextW(dc,label,-1,&text,0x8824);
 if(d->state&0x10){extern int DrawFocusRect(H,const RECT*);DrawFocusRect(dc,&r);}
}
static void drawcombo(const DRAWITEM*d){
 RECT r=d->rect;H dc=d->dc;
 fillcolor(dc,r,(d->state&1)?0x00682d08:TC_PANEL);
 W t[160]={0};if(d->item!=(U)-1)SendMessageW(d->window,0x148,d->item,(IP)t);
 RECT a={r.l+7,r.t,r.r-5,r.b};SetBkMode(dc,1);SetTextColor(dc,TC_TEXT);
 DrawTextW(dc,t,-1,&a,0x8824);
 if(d->state&0x10){extern int DrawFocusRect(H,const RECT*);DrawFocusRect(dc,&r);}
}
static void themebackground(H dc){
 SetMapMode(dc,8);SetWindowExtEx(dc,1200,820,0);SetViewportExtEx(dc,clientW,clientH,0);
 BMI bi={0};bi.size=40;bi.width=1200;bi.height=-820;bi.planes=1;bi.bits=32;
 StretchDIBits(dc,0,0,1200,820,0,0,1200,820,_binary_work_metropolitan_bin_start,&bi,0,0x00cc0020);
 DrawIconEx(dc,25,33,appicon,64,64,0,0,3);
}
/* Tooltips use stable per-tile storage so truncated names remain readable. */
typedef struct {U size,flags;H hwnd;UP id;RECT rect;H inst;W *text;IP data;H reserved;} TINFO;
static H tileTips;static W tileTipText[15][80];
static void themeinitips(void){
 tileTips=CreateWindowExW(8,L"tooltips_class32",L"",0x80000003u,0,0,0,0,mainwin,0,inst,0);
 if(!tileTips)return;
 for(int i=0;i<15;i++){
  TINFO t={0};t.size=sizeof(t);t.flags=0x11;t.hwnd=mainwin;t.id=(UP)gridButtons[i];t.text=tileTipText[i];
  SendMessageW(tileTips,0x432,0,(IP)&t);
 }
}
static void themetip(int slot,int id){
 if(!tileTips||slot<0||slot>=15)return;
 if(id>=0&&id<COUNT(conceptNames))ascii(tileTipText[slot],conceptNames[id],80);else tileTipText[slot][0]=0;
 TINFO t={0};t.size=sizeof(t);t.flags=0x11;t.hwnd=mainwin;t.id=(UP)gridButtons[slot];t.text=tileTipText[slot];
 SendMessageW(tileTips,0x439,0,(IP)&t);
}
