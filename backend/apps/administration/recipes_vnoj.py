"""VNOJ pilot. Use small independent oracles alongside full-size structured cases."""
from functools import lru_cache
from itertools import accumulate, combinations

DP = "Quy hoạch động"
SUPPORTED = frozenset("vsteps qbmax nktick nklineup bonus nkseq qbstr v8org qbschool qbgame "
                      "vr_counting_table vr_counting_paths vr_counting_rec3 vnoicup26_r2_a".split())


def line(a):
    return " ".join(map(str, a))


def vietnamese(code, r, add):
    def solution(py, cpp, slug="", topic=DP):
        return topic, slug, "", "", "", "", py, cpp

    if code.startswith("vr_counting_"):
        from .counting import counting
        return counting(code, r, add, solution)
    if code == "vsteps":
        for n in [1, 2, 100000, *range(3, 24)]:
            bad = set(r.sample(range(2, n+1), r.randrange(n))) if n < 100 else set()
            a,b = 0,1
            for i in range(2,n+1):
                a,b = b,0 if i in bad else (a+b)%14062008
            add(f"{n} {len(bad)}\n"+line(sorted(bad)), b)
        return solution("""import sys
n,k,*bad=map(int,sys.stdin.read().split())
dp=[0,1]+[0]*n
holes=set(bad)
for i in range(2,n+1):
 if i not in holes:dp[i]=(dp[i-1]+dp[i-2])%14062008
print(dp[n])""", """int n,k,x;cin>>n>>k;vector<int>d(n+3);d[1]=1;
while(k--){cin>>x;d[x]=-1;}
for(int i=1;i<=n;i++)if(d[i]>0)for(int j=i+1;j<=i+2;j++)if(d[j]>=0)d[j]=(d[j]+d[i])%14062008;
cout<<max(0,d[n]);""", "fibonacci-dp")
    if code == "qbmax":
        for n in [1, 100, *range(2, 23)]:
            m = n if n in (1,100) else r.randint(1,10)
            a = [[r.randint(-100, -1 if n%4==0 else 100) for _ in range(n)] for _ in range(m)]

            @lru_cache(None)
            def best(i,j):
                return a[i][j]+(max(best(k,j+1) for k in range(max(0,i-1),min(m,i+2))) if j+1<n else 0)
            add(f"{m} {n}\n"+"\n".join(map(line,a)), max(best(i,0) for i in range(m)))
        return solution("""m,n=map(int,input().split())
a=[list(map(int,input().split())) for _ in range(m)]
d=[0]*m
for col in zip(*a):
 d=[v+max(d[max(i-1,0):i+2]) for i,v in enumerate(col)]
print(max(d))""", """int m,n,a[101][101];cin>>m>>n;
for(int i=0;i<m;i++)for(int j=0;j<n;j++)cin>>a[i][j];
for(int j=1;j<n;j++)for(int i=0;i<m;i++){int t=-100000;
for(int k=max(0,i-1);k<=min(m-1,i+1);k++)t=max(t,a[k][j-1]);a[i][j]+=t;}
int b=-100000;for(int i=0;i<m;i++)b=max(b,a[i][n-1]);cout<<b;""")
    if code == "nktick":
        for n in [1, 60000, *range(2, 22)]:
            a,b = [[r.randint(1,30000) for _ in range(k)] for k in (n,n-1)]
            x,y = 0,a[0]
            for u,v in zip(a[1:],b):
                x,y = y,min(y+u,x+v)
            add(f"{n}\n{line(a)}\n{line(b)}",y)
        return solution("""import sys
n,*a=map(int,sys.stdin.read().split())
d=[0,a[0]]
for i in range(1,n):d.append(min(d[-1]+a[i],d[-2]+a[n+i-1]))
print(d[n])""", """int n;cin>>n;vector<int>a(n),b(n),d(n+1);for(int &x:a)cin>>x;for(int i=1;i<n;i++)cin>>b[i];
d[n-1]=a[n-1];for(int i=n-2;i>=0;i--)d[i]=min(a[i]+d[i+1],b[i+1]+d[i+2]);cout<<d[0];""")
    if code == "nklineup":
        for n in [1, 50000, *range(2, 23)]:
            a = [r.randint(1,1000000) for _ in range(n)]
            queries = [(1,n),(n,n)]+[tuple(sorted((r.randint(1,n),r.randint(1,n)))) for _ in range(20)]
            add(f"{n} {len(queries)}\n"+"\n".join(map(str,a))+"\n"+"\n".join(map(line,queries)),
                "\n".join(str(max(a[l-1:h])-min(a[l-1:h])) for l,h in queries))
        return solution("""import sys
it=iter(map(int,sys.stdin.buffer.read().split()))
n,q=next(it),next(it)
a=[next(it) for _ in range(n)]
low,high=[a],[a]
s=1
while 2*s<=n:
 low.append(list(map(min,low[-1],low[-1][s:])))
 high.append(list(map(max,high[-1],high[-1][s:])))
 s*=2
for _ in range(q):
 l,h=next(it)-1,next(it)
 k=(h-l).bit_length()-1
 j=h-(1<<k)
 print(max(high[k][l],high[k][j])-min(low[k][l],low[k][j]))""", """int n,q;cin>>n>>q;vector<int>a(2*n),b(2*n);for(int i=n;i<2*n;i++){cin>>a[i];b[i]=a[i];}
for(int i=n-1;i;i--){a[i]=min(a[2*i],a[2*i+1]);b[i]=max(b[2*i],b[2*i+1]);}
while(q--){int l,h,x=1000001,y=0;cin>>l>>h;
auto use=[&](int i){x=min(x,a[i]);y=max(y,b[i]);};
for(l+=n-1,h+=n;l<h;l/=2,h/=2){if(l&1)use(l++);if(h&1)use(--h);}cout<<y-x<<'\\n';}""",
                        "segment-tree", "Cấu trúc dữ liệu")
    if code == "bonus":
        for n in [1, *range(2,23)]:
            k = r.randint((n+2)//3,n)
            a = [[r.randint(1,1000) for _ in range(n)] for _ in range(n)]
            add(f"{n} {k}\n"+"\n".join(map(line,a)),
                max(sum(sum(row[j:j+k]) for row in a[i:i+k]) for i in range(n-k+1) for j in range(n-k+1)))
        return solution("""n,k=map(int,input().split())
rows=[list(map(int,input().split())) for _ in range(n)]
s=[0]*n
ans=0
for i,row in enumerate(rows):
 s=list(map(int.__add__,s,row))
 if i>=k:s=list(map(int.__sub__,s,rows[i-k]))
 if i>=k-1:
  t=sum(s[:k])
  ans=max(ans,t)
  for j in range(k,n):
   t+=s[j]-s[j-k]
   ans=max(ans,t)
print(ans)""", """int n,k,x,b=0;cin>>n>>k;vector<vector<int>>d(n+1,vector<int>(n+1));
for(int i=1;i<=n;i++)for(int j=1;j<=n;j++){cin>>x;d[i][j]=x+d[i-1][j]+d[i][j-1]-d[i-1][j-1];
if(min(i,j)>=k)b=max(b,d[i][j]-d[i-k][j]-d[i][j-k]+d[i-k][j-k]);}cout<<b;""", topic="Mảng")
    if code == "nkseq":
        for n in range(1,24):
            a = [r.randint(-10,12) for _ in range(n)]
            add(f"{n}\n"+line(a),sum(min(accumulate(a[i:]+a[:i]))>0 for i in range(n)))
        add("100000\n"+line([1]*100000),100000)
        return solution("""from collections import deque
from itertools import accumulate
n=int(input())
a=list(map(int,input().split()))
p=list(accumulate(a+a,initial=0))
q=deque()
ans=0
for i in range(1,2*n):
 while q and q[0]<=i-n:q.popleft()
 while q and p[q[-1]]>=p[i]:q.pop()
 q.append(i)
 if i>=n and p[q[0]]>p[i-n]:ans+=1
print(ans)""","""int n;cin>>n;vector<long long>p(n+1),s(n+2,LLONG_MAX);for(int i=1;i<=n;i++){cin>>p[i];p[i]+=p[i-1];}
for(int i=n;i;i--)s[i]=min(s[i+1],p[i]);long long m=0;int ans=0;
for(int i=0;i<n;i++){m=min(m,p[i]);ans+=s[i+1]>p[i]&&m+p[n]>p[i];}cout<<ans;""",topic="Mảng")
    if code == "qbstr":
        for n in range(1,23):
            a,b = ["".join(r.choices("ABCD", k=n)) for _ in range(2)]

            @lru_cache(None)
            def lcs(i,j):
                if not min(i,j):
                    return 0
                if a[i-1]==b[j-1]:
                    return 1+lcs(i-1,j-1)
                return max(lcs(i,j-1),lcs(i-1,j))
            add(a+"\n"+b,lcs(n,n))
        add("a"*2000+"\n"+"b"*2000,0)
        return solution("""a,b=input(),input()
m={}
for i,x in enumerate(b):m[x]=m.get(x,0)|(1<<i)
s=0
for x in a:
 t=m.get(x,0)|s
 s=t&~(t-((s<<1)|1))
print(s.bit_count())""","""string a,b;getline(cin,a);getline(cin,b);vector<int>d(b.size()+1);
for(char x:a){int t=0;for(int i=1;i<=b.size();i++){int y=d[i];d[i]=x==b[i-1]?t+1:max(y,d[i-1]);t=y;}}cout<<d.back();""",
                        "longest-common-subsequence")
    if code == "v8org":
        for i in range(22):
            n=r.randint(4,11)
            k=r.randint(1,n)
            parents=[r.randrange(j) for j in range(1,n)]
            def safe(removed):
                sizes=[int(x not in removed) for x in range(n)]
                for j in range(n-1,0,-1):
                    if parents[j-1] not in removed:
                        sizes[parents[j-1]]+=sizes[j]
                return max(sizes)<k
            add(f"{k}\n{n}\n"+line(v+1 for v in parents),
                next(t for t in range(n+1) if any(safe(c) for c in combinations(range(n),t))))
        return solution("""import sys
k,n,*p=map(int,sys.stdin.read().split())
g=[[] for _ in range(n)]
for i,v in enumerate(p,1):g[v-1].append(i)
order=[0]
for v in order:order.extend(g[v])
s=[1]*n
ans=0
for v in reversed(order):
 s[v]+=sum(s[u] for u in g[v])
 if s[v]>=k:ans+=1;s[v]=0
print(ans)""","""int k,n,p;cin>>k>>n;vector<vector<int>>g(n);for(int i=1;i<n;i++){cin>>p;g[p-1].push_back(i);}
int ans=0;function<int(int)>f=[&](int u){int t=1;for(int v:g[u])t+=f(v);if(t>=k){ans++;return 0;}return t;};f(0);cout<<ans;""")
    if code == "qbschool":
        for turn in range(22):
            n = r.randint(3,10)
            edges=[(r.randint(1,2),u,v,r.randint(1,9)) for u in range(1,n) for v in range(u+1,n+1)
                   if v==u+1 or r.random()<0.3]
            g=[[] for _ in range(n+1)]
            for k,u,v,w in edges:
                g[u].append((v,w))
                if k==2:g[v].append((u,w))
            costs=[]
            def visit(u,seen,c):
                if u==n:
                    costs.append(c)
                    return
                for v,w in g[u]:
                    if v not in seen:visit(v,seen|{v},c+w)
            visit(1,{1},0)
            add(f"{n} {len(edges)}\n"+"\n".join(map(line,edges)),f"{min(costs)} {costs.count(min(costs))}")
        return solution("""from heapq import heappush,heappop
n,m=map(int,input().split())
g=[[] for _ in range(n+1)]
for _ in range(m):
 k,u,v,w=map(int,input().split())
 g[u].append((v,w))
 if k==2:g[v].append((u,w))
d=[10**18]*(n+1)
cnt=[0]*(n+1)
d[1],cnt[1]=0,1
q=[(0,1)]
while q:
 x,u=heappop(q)
 if x!=d[u]:continue
 for v,w in g[u]:
  y=x+w
  if y<d[v]:
   d[v],cnt[v]=y,cnt[u]
   heappush(q,(y,v))
  elif y==d[v]:cnt[v]+=cnt[u]
print(d[n],cnt[n])""","""int n,m,k,u,v,w;cin>>n>>m;vector<vector<pair<int,int>>>g(n+1);
while(m--){cin>>k>>u>>v>>w;g[u].push_back({v,w});if(k==2)g[v].push_back({u,w});}
vector<long long>d(n+1,1LL<<60),c(n+1);d[1]=0;c[1]=1;set<pair<long long,int>>q={{0,1}};
while(!q.empty()){auto [x,i]=*q.begin();q.erase(q.begin());for(auto [j,b]:g[i]){
if(d[j]>x+b){q.erase({d[j],j});d[j]=x+b;c[j]=c[i];q.insert({d[j],j});}else if(d[j]==x+b)c[j]+=c[i];}}
cout<<d[n]<<' '<<c[n];""","dijkstra","Đồ thị")
    if code == "qbgame":
        for n in range(1,23):
            a = [[r.randint(-10,-1 if n==1 else 20) for _ in range(n)] for _ in range(8)]
            dp={0:0}
            for row in zip(*a):
                for pos,v in enumerate(row):
                    new={}
                    for mask,x in dp.items():
                        y=mask*2%256
                        new[y]=max(new.get(y,x),x)
                        if not mask&128 and (pos==0 or not mask&1):
                            new[y+1]=max(new.get(y+1,x+v),x+v)
                    dp=new
            add(str(n)+"\n"+"\n".join(map(line,a)),max(dp.values()) or max(map(max,a)))
        return solution("""n=int(input())
a=[list(map(int,input().split())) for _ in range(8)]
m=[x for x in range(256) if not x&(x<<1)]
link=[[j for j,y in enumerate(m) if not x&y] for x in m]
bits=[[i for i in range(8) if x>>i&1] for x in m]
d=[0]*len(m)
for col in zip(*a):
 d=[max(map(d.__getitem__,l))+sum(map(col.__getitem__,b)) for l,b in zip(link,bits)]
print(max(d) or max(map(max,a)))""","""int n;cin>>n;vector<vector<int>>a(8,vector<int>(n));int hi=INT_MIN;
for(auto &r:a)for(auto &v:r){cin>>v;hi=max(hi,v);}vector<long long>d(256);
for(int j=0;j<n;j++){vector<long long>e(256);for(int b=1;b<256;b*=2)for(int s=0;s<256;s++)if(s&b)d[s]=max(d[s],d[s^b]);
for(int s=0;s<256;s++)if(!(s&(s>>1))){e[s]=d[s^255];for(int i=0;i<8;i++)if(s>>i&1)e[s]+=a[i][j];}d.swap(e);}
cout<<(hi<0?hi:*max_element(d.begin(),d.end()));""")
