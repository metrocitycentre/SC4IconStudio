/* Search is scoped to the current filtered list. Page through results in
   groups of fifteen, keeping the combo and the selected thumbnail in sync. */
static int matchesquery(const char*s,const W*q){
 if(!q[0])return 1;
 for(int i=0;s[i];i++){
  int j=0;while(q[j]&&s[i+j]){
   int a=(unsigned char)s[i+j],b=q[j];
   if(a>='A'&&a<='Z')a+=32;if(b>='A'&&b<='Z')b+=32;
   if(a!=b)break;j++;
  }
  if(!q[j])return 1;
 }return 0;
}
static void addnum(W*d,int v,int cap){
 W rev[16],tmp[16];int n=0;
 do{rev[n++]=(W)('0'+v%10);v/=10;}while(v);
 for(int i=0;i<n;i++)tmp[i]=rev[n-1-i];tmp[n]=0;cat(d,tmp,cap);
}
static void refreshgrid(int reset){
 if(!gridReady)return;
 if(reset)gridPage=0;
 W q[80];GetWindowTextW(searchEdit,q,80);gridN=0;
 for(int i=0;i<visibleCount;i++)if(matchesquery(conceptNames[visibleIds[i]],q))gridMatches[gridN++]=i;
 int pages=(gridN+14)/15;if(pages<1)pages=1;
 if(gridPage<0)gridPage=0;if(gridPage>=pages)gridPage=pages-1;
 W text[80]={0};addnum(text,gridN,80);cat(text,L" results  |  Page ",80);
 addnum(text,gridPage+1,80);cat(text,L" of ",80);addnum(text,pages,80);SetWindowTextW(gridCount,text);
 EnableWindow(gridPrev,gridPage>0);EnableWindow(gridNext,gridPage+1<pages);
 for(int i=0;i<15;i++){
  int show=activeTab==0&&gridPage*15+i<gridN;
  ShowWindow(gridButtons[i],show?5:0);InvalidateRect(gridButtons[i],0,1);
 }
}
static void selectgrid(int slot){
 int n=gridPage*15+slot;if(n<0||n>=gridN)return;
 setsel(iconcombo,gridMatches[n]);generate();refreshgrid(0);
 EnableWindow(savebtn,1);status(L"Icon selected.");
}
static void drawgrid(const DRAWITEM*d){
 int slot=(int)d->id-400,n=gridPage*15+slot;
 H dc=d->dc;RECT r=d->rect;int selected=n<gridN&&gridMatches[n]==sel(iconcombo);
 fillcolor(dc,r,selected?0x00f2e4d4:0x00ffffff);
 RECT e={r.l,r.t,r.r,r.t+1};fillcolor(dc,e,selected?0x00824f2b:0x00d6d6d6);
 e=(RECT){r.l,r.b-1,r.r,r.b};fillcolor(dc,e,selected?0x00824f2b:0x00d6d6d6);
 e=(RECT){r.l,r.t,r.l+1,r.b};fillcolor(dc,e,selected?0x00824f2b:0x00d6d6d6);
 e=(RECT){r.r-1,r.t,r.r,r.b};fillcolor(dc,e,selected?0x00824f2b:0x00d6d6d6);
 if(n>=gridN)return;
 int id=visibleIds[gridMatches[n]],m=sel(maincombo);if(m<0||m>=COUNT(menus))m=0;
 const unsigned char*ring=menuring(m,sel(subcombo));static unsigned char thumb[44*44*4];
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int p=(y*44+x)*4,q=(y*44+x)*2,rp=(y*176+44+x)*4;
  unsigned char c[4];memcpy(c,background+rp,4);
  unsigned char shadow[4]={14,22,42,sprites[id][q+1]},face[4]={247,248,250,sprites[id][q]};
  over(c,shadow);over(c,face);over(c,ring+rp);
  int bg=((x/4+y/4)&1)?62:48,a=c[3];
  thumb[p]=(c[2]*a+bg*(255-a))/255;thumb[p+1]=(c[1]*a+bg*(255-a))/255;
  thumb[p+2]=(c[0]*a+bg*(255-a))/255;thumb[p+3]=255;
 }
 BMI bi={0};bi.size=40;bi.width=44;bi.height=-44;bi.planes=1;bi.bits=32;
 StretchDIBits(dc,r.l+3,r.t+4,34,34,0,0,44,44,thumb,&bi,0,0x00cc0020);
 W name[80];ascii(name,conceptNames[id],80);RECT text={r.l+40,r.t+2,r.r-4,r.b-2};
 SetBkMode(dc,1);SetTextColor(dc,0x00202020);DrawTextW(dc,name,-1,&text,0x8824);
}
