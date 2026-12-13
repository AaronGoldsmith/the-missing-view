#include <cmath>
#include <algorithm>
using namespace std;
extern "C" void stroke(float* img,int W,int H,double* a,int n,double ca,double sa,double sc,double x0,double y0,double w,double k){
    for(int i=0;i<n;i++,a+=12){
        double x=x0+sc*(ca*a[0]+sa*a[2]),y=y0-sc*(ca*a[1]+sa*a[3]);
        double dx=sc*(ca*a[4]+sa*a[6]),dy=-sc*(ca*a[5]+sa*a[7]);
        double len2=dx*dx+dy*dy;
        if(len2<1e-16) continue;
        double rad=a[8]*w;
        double var=rad*rad+.156, sigma=sqrt(var), lim=2.9*sigma;
        int l=max(0,(int)floor(min(x,x+dx)-lim)), r=min(W-1,(int)ceil(max(x,x+dx)+lim)),t=max(0,(int)floor(min(y,y+dy)-lim)),b=min(H-1,(int)ceil(max(y,y+dy)+lim));
        double u=1/len2, amp=k*rad/sigma*min(1.,sqrt(len2)/(.91*sigma));
        for(int iy=t;iy<=b;iy++){
           double py=iy-y;for(int ix=l;ix<=r;ix++){
              double px=ix-x, dot=(px*dx+py*dy)*u;
              double d=clamp(dot,0.,1.),tx=px-d*dx,ty=py-d*dy;
              double q=(tx*tx+ty*ty)/var;if(q>8.41)continue;
              double val=amp*exp(-.5*q)*((dot<0||dot>1)?.43:1.);
              float *p=img+(iy*W+ix)*3;
              p[0]+=val*a[9]; p[1]+=val*a[10];p[2]+=val*a[11];
           }
        }
    }
}
