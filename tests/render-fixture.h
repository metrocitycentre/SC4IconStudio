/* Generated from custom.c by tests/sync-render-fixture.py. */
static int number(const char**pp){
 const char*p=skip(*pp);if(*p<'0'||*p>'9'){*pp=p;return -1;}
 int n=0;while(*p>='0'&&*p<='9'){n=clamp(n*10+*p-'0',0,1000);p++;}
 *pp=p;return n;
}
static int inside(int x,int y,int *v,int n){
 int hit=0;for(int i=0,j=n-1;i<n;j=i++){
  int xi=v[2*i],yi=v[2*i+1],xj=v[2*j],yj=v[2*j+1];
  if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)hit=!hit;
 }return hit;
}
static int nearline(int x,int y,int ax,int ay,int bx,int by,int width){
 int dx=bx-ax,dy=by-ay,px=x-ax,py=y-ay,l=dx*dx+dy*dy,d=px*dx+py*dy;
 if(!l||d<=0)return 4*(px*px+py*py)<=width*width;
 if(d>=l){px=x-bx;py=y-by;return 4*(px*px+py*py)<=width*width;}
 IP cross=(IP)px*dy-(IP)py*dx;
 return 4*cross*cross<=(IP)width*width*l;
}
static int renderdrawing(void){
 clearbuf(hiMask,0,sizeof(hiMask));const char*p=drawing;int shapes=0;
 while(*(p=skip(p))&&shapes<64){
  int type=*p++;if(type<'A'||type>'Z')return 0;
  int v[32],n=0;p=skip(p);
  while(*p&&*p!=';'&&n<32){int a=number(&p);if(a<0||a>100)return 0;v[n++]=a;p=skip(p);}
  if(*p==';')p++;else if(*p)return 0;
  if(!((type=='C'||type=='H')&&n==3)&&!((type=='R'||type=='Q'||type=='E'||type=='O')&&n==4)
   &&!(type=='L'&&n==5)&&!(type=='B'&&n==7)&&!(type=='P'&&n>=6&&n%2==0))return 0;
  shapes++;
  for(int yy=32;yy<144;yy++)for(int xx=32;xx<144;xx++){
   int x=(xx-32)*100/112,y=(yy-32)*100/112,hit=0;
   if(type=='C'||type=='H'){int dx=x-v[0],dy=y-v[1];hit=dx*dx+dy*dy<=v[2]*v[2];}
   if(type=='R'||type=='Q')hit=x>=v[0]&&y>=v[1]&&x<v[0]+v[2]&&y<v[1]+v[3];
   if((type=='E'||type=='O')&&v[2]&&v[3]){IP dx=x-v[0],dy=y-v[1],rx=v[2],ry=v[3];hit=dx*dx*ry*ry+dy*dy*rx*rx<=rx*rx*ry*ry;}
   if(type=='L')hit=nearline(x,y,v[0],v[1],v[2],v[3],v[4]);
   if(type=='B'){
    int ax=v[0],ay=v[1];
    for(int t=1;t<=12&&!hit;t++){
     int u=12-t,bx=(u*u*v[0]+2*u*t*v[2]+t*t*v[4]+72)/144;
     int by=(u*u*v[1]+2*u*t*v[3]+t*t*v[5]+72)/144;
     hit=nearline(x,y,ax,ay,bx,by,v[6]);ax=bx;ay=by;
    }
   }
   if(type=='P')hit=inside(x,y,v,n/2);
   if(hit)hiMask[yy*176+xx]=(type=='H'||type=='Q'||type=='O')?0:255;
  }
 }
 if(!shapes||*skip(p))return 0;
 if(mirrorDrawing){
  for(int y=32;y<144;y++)for(int x=32;x<88;x++){
   int a=y*176+x,b=y*176+175-x;unsigned char t=hiMask[a];hiMask[a]=hiMask[b];hiMask[b]=t;
  }
 }
 unsigned char fg[44*44];int total=0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int t=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)t+=hiMask[(y*4+j)*176+x*4+i];
  fg[y*44+x]=(unsigned char)((t+8)/16);total+=fg[y*44+x];
 }
 int visible=0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int dx=x-22,dy=y-22;if(dx*dx+dy*dy<=14*14)visible+=fg[y*44+x];
 }
 /* Reject empty, nearly solid, or heavily clipped artwork. */
 if(total<9000||visible<9000||visible*100<total*85||visible>140000)return 0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int s=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
   int xx=x-1+i,yy=y-2+j;if(xx>=0&&xx<44&&yy>=0&&yy<44)s+=fg[yy*44+xx];
  }
  int k=(y*44+x)*2;int dx=x-22,dy=y-22;
  customSprite[k]=(dx*dx+dy*dy<=14*14)?fg[y*44+x]:0;
  customSprite[k+1]=(dx*dx+dy*dy<=14*14)?(unsigned char)(s*72/900):0;
 }
 return 1;
}
