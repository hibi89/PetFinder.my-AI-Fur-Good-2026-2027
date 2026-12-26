/* Browser implementation of train.py. Inputs are flat row-major grayscale arrays. */
(function(){
  const {grid:n,weights}=window.SameSpotModel, N=n*n
  const masks=[[0,0,0],[.50,.42,.082],[.35,.40,.018],[.65,.40,.018],[.5,.58,.025]].map(([cx,cy,spread])=>{
    const a=Float64Array.from({length:N},(_,i)=>{
      const x=(i%n+.5)/n, y=(Math.floor(i/n)+.5)/n
      return spread ? Math.exp(-((x-cx)**2+(y-cy)**2)/spread) : 1
    })
    const total=a.reduce((s,v)=>s+v,0)
    return a.map(v=>v/total)
  })
  function describe(gray){
    if(gray.length!==N)throw Error('Invalid grid')
    const a=Float64Array.from(gray),gx=new Float64Array(N),gy=new Float64Array(N),edge=new Float64Array(N)
    for(let y=1;y<n-1;y++)for(let x=1;x<n-1;x++){
      const i=y*n+x
      gx[i]=a[i+1]-a[i-1];gy[i]=a[i+n]-a[i-n]
      edge[i]=Math.hypot(gx[i],gy[i])
    }
    return {a,gx,gy,edge}
  }
  function features(p,q){
    const out=[]
    for(const w of masks){
      let mag1=4,mag2=4,dot=0
      for(const name of ['a','edge']){
        let x=0,y=0,xx=0,yy=0,xy=0
        for(let i=0;i<N;i++){
          const a=p[name][i],b=q[name][i],k=w[i]
          x+=a*k;y+=b*k;xx+=a*a*k;yy+=b*b*k;xy+=a*b*k
        }
        out.push((xy-x*y)/Math.sqrt((xx-x*x+4)*(yy-y*y+4)))
        if(name==='edge'){mag1+=xx;mag2+=yy}
      }
      for(let i=0;i<N;i++)dot+=w[i]*(p.gx[i]*q.gx[i]+p.gy[i]*q.gy[i])
      out.push(dot/Math.sqrt(mag1*mag2), Math.abs(.5*Math.log(mag1/mag2)),.5*Math.log(mag2))
    }
    return out
  }
  function compare(p,q){
    const x=features(p,q)
    return {score:x.reduce((s,v,i)=>s+weights[i]*v,0),features:x}
  }
  window.SameSpotRank={describe,compare}
})()
