/* Trace a bounded image mask into closed polygon contours. Smooth the contour
   vertices once, then rasterize the paths with even/odd filling at 4x scale. */
#define TG 64
#define TN (TG+1)
#define TV 18000
typedef struct {int x,y;} TPoint;
static unsigned char tmask[TG*TG],tedges[TN*TN];
static TPoint vertices[TV],smoothVertices[TV];
static int contourStart[5000],contourCount;
static int crossings[TV];

static int colorDiff(const unsigned char*a,const unsigned char*b){
 int d=0;for(int k=0;k<3;k++){int v=(int)a[k]-b[k];if(v<0)v=-v;if(v>d)d=v;}return d;
}
/* Median border colour resists a stray mark at the edge. The 80th percentile
   border distance adapts the threshold to mildly textured backgrounds. */
static int histQuantile(const int *hist,int count,int target){
 int seen=0;for(int i=0;i<256;i++){seen+=hist[i];if(seen*100>=count*target)return i;}return 255;
}
static void makeMask(void){
 int hist[3][256]={{0}},dist[256]={0},n=0,opaque=0;
 int left=thumbLeft,top=thumbTop,right=left+thumbWidth-1,bottom=top+thumbHeight-1;
 for(int y=top;y<=bottom;y++)for(int x=left;x<=right;x++)
  if(sourceThumb[(y*88+x)*4+3]>220)opaque++;
 int opaqueBorder=thumbWidth>0&&thumbHeight>0&&opaque*100>=thumbWidth*thumbHeight*95;
 if(opaqueBorder)for(int y=top;y<=bottom;y++)for(int x=left;x<=right;x++)
  if(x<=left+1||x>=right-1||y<=top+1||y>=bottom-1){
   const unsigned char*p=sourceThumb+(y*88+x)*4;
   if(p[3]>220){for(int k=0;k<3;k++)hist[k][p[k]]++;n++;}
  }
 unsigned char bg[3]={255,255,255};if(n)for(int k=0;k<3;k++)bg[k]=histQuantile(hist[k],n,50);
 if(n)for(int y=top;y<=bottom;y++)for(int x=left;x<=right;x++)
  if(x<=left+1||x>=right-1||y<=top+1||y>=bottom-1){
   const unsigned char*p=sourceThumb+(y*88+x)*4;if(p[3]>220)dist[colorDiff(p,bg)]++;
  }
 int threshold=n?histQuantile(dist,n,80)+24:48;
 if(threshold<32)threshold=32;if(threshold>80)threshold=80;
 unsigned char initial[TG*TG];
 for(int y=0;y<TG;y++)for(int x=0;x<TG;x++){
  int hits=0;
  for(int j=0;j<2;j++)for(int i=0;i<2;i++){
   int sx=(x*2+i)*88/(TG*2),sy=(y*2+j)*88/(TG*2);
   const unsigned char*p=sourceThumb+(sy*88+sx)*4;
   if(p[3]>70&&(!opaqueBorder||colorDiff(p,bg)>threshold))hits++;
  }
  initial[y*TG+x]=hits>=2;
 }
 for(int y=0;y<TG;y++)for(int x=0;x<TG;x++){
  int count=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
   int xx=x+i,yy=y+j;if(xx>=0&&xx<TG&&yy>=0&&yy<TG)count+=initial[yy*TG+xx];
  }
  /* Keep connected thin strokes while removing isolated pixels. */
  tmask[y*TG+x]=count>=4||(initial[y*TG+x]&&count>=3);
 }
 /* Discard tiny isolated components without filling enclosed holes. */
 static unsigned char visited[TG*TG];static int queue[TG*TG];memset(visited,0,sizeof(visited));
 for(int i=0;i<TG*TG;i++)if(tmask[i]&&!visited[i]){
  int head=0,tail=0;queue[tail++]=i;visited[i]=1;
  while(head<tail){int v=queue[head++],x=v%TG,y=v/TG;
   for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
    int xx=x+dx,yy=y+dy;if(xx<0||xx>=TG||yy<0||yy>=TG)continue;
    int z=yy*TG+xx;if(tmask[z]&&!visited[z]){visited[z]=1;queue[tail++]=z;}
   }
  }
  if(tail<3)for(int j=0;j<tail;j++)tmask[queue[j]]=0;
 }
}
static int maskAt(int x,int y){return x>=0&&x<TG&&y>=0&&y<TG&&tmask[y*TG+x];}
static void addEdge(int x,int y,int dir){tedges[y*TN+x]|=(unsigned char)(1<<dir);}
static int traceContours(void){
 static const int dx[]={1,0,-1,0},dy[]={0,1,0,-1};
 memset(tedges,0,sizeof(tedges));contourCount=0;int used=0;
 for(int y=0;y<TG;y++)for(int x=0;x<TG;x++)if(maskAt(x,y)){
  if(!maskAt(x,y-1))addEdge(x,y,0);
  if(!maskAt(x+1,y))addEdge(x+1,y,1);
  if(!maskAt(x,y+1))addEdge(x+1,y+1,2);
  if(!maskAt(x-1,y))addEdge(x,y+1,3);
 }
 for(int sy=0;sy<TN;sy++)for(int sx=0;sx<TN;sx++)while(tedges[sy*TN+sx]){
  if(contourCount>=4999)return 0;
  int dir=0;while(!(tedges[sy*TN+sx]&(1<<dir)))dir++;
  int x=sx,y=sy,start=used,prev=-1,steps=0;
  contourStart[contourCount++]=used;
  do {
   if(used>=TV-1||++steps>4*TG*TG)return 0;
   if(dir!=prev){vertices[used++]=(TPoint){x*256,y*256};prev=dir;}
   tedges[y*TN+x]&=(unsigned char)~(1<<dir);x+=dx[dir];y+=dy[dir];
   if(x==sx&&y==sy)break;
   int e=tedges[y*TN+x],next=-1;
   for(int j=0;j<4;j++){int d=(dir+(int[]){1,0,3,2}[j])&3;if(e&(1<<d)){next=d;break;}}
   if(next<0)return 0;dir=next;
  }while(1);
  if(used-start<3){used=start;contourCount--;}
 }
 contourStart[contourCount]=used;
 for(int c=0;c<contourCount;c++){
  int a=contourStart[c],b=contourStart[c+1];
  for(int i=a;i<b;i++){
   TPoint p=vertices[i==a?b-1:i-1],q=vertices[i],r=vertices[i+1==b?a:i+1];
   smoothVertices[i]=(TPoint){(p.x+6*q.x+r.x)/8,(p.y+6*q.y+r.y)/8};
  }
 }
 return contourCount>0;
}
static int rasterContours(void){
 unsigned char coverage[44*44]={0};int total=0;
 /* Scan the 28-pixel icon area at four samples per pixel. */
 for(int row=0;row<112;row++){
  int y=(row*2+1)*TG*256/(112*2),n=0;
  for(int c=0;c<contourCount;c++){
   int a=contourStart[c],b=contourStart[c+1];
   for(int i=a;i<b;i++){
    TPoint p=smoothVertices[i],q=smoothVertices[i+1==b?a:i+1];
    if((p.y>y)==(q.y>y))continue;
    if(n>=TV)return 0;
    crossings[n++]=p.x+(int)(((IP)(q.x-p.x)*(y-p.y))/(q.y-p.y));
   }
  }
  for(int i=1;i<n;i++){int v=crossings[i],j=i;while(j&&crossings[j-1]>v){crossings[j]=crossings[j-1];j--;}crossings[j]=v;}
  for(int col=0,j=0;col<112;col++){
   int x=(col*2+1)*TG*256/(112*2);while(j<n&&crossings[j]<=x)j++;
   if(j&1)coverage[(8+row/4)*44+8+col/4]++;
  }
 }
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int k=(y*44+x)*2,dx=x-22,dy=y-22;
  int a=dx*dx+dy*dy<=14*14?(coverage[y*44+x]*255+8)/16:0;
  importSprite[k]=a;importSprite[k+1]=0;total+=a;
 }
 if(total<1000)return 0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int s=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
   int xx=x-1+i,yy=y-2+j;if(xx>=0&&xx<44&&yy>=0&&yy<44)s+=importSprite[(yy*44+xx)*2];
  }
  int dx=x-22,dy=y-22;if(dx*dx+dy*dy<=14*14)importSprite[(y*44+x)*2+1]=(unsigned char)(s*72/900);
 }
 return 1;
}
static void makeColorSprite(void){
 memset(colorSprite,0,sizeof(colorSprite));
 for(int y=8;y<36;y++)for(int x=8;x<36;x++){
  int dx=x-22,dy=y-22;if(dx*dx+dy*dy>14*14)continue;
  int sum[3]={0},alpha=0;
  for(int j=0;j<3;j++)for(int i=0;i<3;i++){
   int sx=((x-8)*3+i)*88/84,sy=((y-8)*3+j)*88/84;
   const unsigned char*p=sourceThumb+(sy*88+sx)*4;
   alpha+=p[3];for(int k=0;k<3;k++)sum[k]+=p[2-k]*p[3];
  }
  unsigned char*d=colorSprite+(y*44+x)*4;
  if(alpha){for(int k=0;k<3;k++)d[k]=sum[k]/alpha;d[3]=(alpha+4)/9;}
 }
}
static int vectorizeimage(void){
 makeColorSprite();colorReady=0;
 for(int i=3;i<sizeof(colorSprite);i+=4)if(colorSprite[i]){colorReady=1;break;}
 if(!colorReady)return 0;
 makeMask();
 traceValid=traceContours()&&rasterContours();
 if(!traceValid){memset(importSprite,0,sizeof(importSprite));if(!preserveColor)return 0;}
 for(int y=0;y<88;y++)for(int x=0;x<88;x++){
  int k=(y*88+x)*4;
  int xx=8+x*28/88,yy=8+y*28/88;
  int a=importSprite[(yy*44+xx)*2],bg=0x55;
  sampleDisplay[k]=(unsigned char)(bg+(250-bg)*a/255);
  sampleDisplay[k+1]=(unsigned char)(bg+(245-bg)*a/255);
  sampleDisplay[k+2]=(unsigned char)(bg+(232-bg)*a/255);
  sampleDisplay[k+3]=255;
 }
 sampled=1;waitingSample=0;return 1;
}
