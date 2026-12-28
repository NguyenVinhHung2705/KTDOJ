"""Independent small oracles and structured extremes for VNOJ counting tasks."""
from itertools import product
from math import comb

MOD = 1_000_000_007


def counting(code, r, add, solution):
    if code == "vr_counting_table":
        # Include constraints in the displayed group names even for a locally edited statement.
        first, empty, two, full = "1 · T ≤ 100, n ≤ 8, k ≤ 5", "2 · m = 0", "3 · k = 2", "4 · Toàn bộ"
        for i in range(20):
            lines, answers = [], []
            for n in range(3, 8):
                k = r.randint(1, 4)
                fixed = {p: r.randrange(k) for p in r.sample(range(n), r.randint(0, n))}
                lines.append(f"{n} {k} {len(fixed)}")
                lines.extend(f"{p+1} {c+1}" for p, c in fixed.items())
                answers.append(sum(all(a[j] != a[j-1] for j in range(n)) and
                                   all(a[p] == c for p, c in fixed.items())
                                   for a in product(range(k), repeat=n)))
            add("5\n" + "\n".join(lines), "\n".join(map(str, answers)), first, 25)
        add("3\n3 1 0\n4 2 0\n5 2 0", "0\n2\n0", empty, 20)
        add(f"1\n{10**18} {10**9} 0", (pow(10**9-1, 10**18, MOD)+10**9-1) % MOD, empty, 20)
        add("1\n200000 2 200000\n" + "\n".join(f"{j} {1+j%2}" for j in range(200000, 0, -1)), 1, two, 20)
        add("2\n1000001 2 1\n8 2\n1000000 2 2\n4 2\n2 1", "0\n0", two, 20)
        # Fixing the first color divides the total for the cycle by k.
        for n, k in [(12345, 3), (10**18, 10**9)]:
            cycles = pow(k-1, n, MOD) + (-1)**n * (k-1)
            add(f"1\n{n} {k} 1\n1 {k}", cycles * pow(k, -1, MOD) % MOD, full, 35)
        add("1\n100000 7 2\n100000 3\n1 3", 0, full, 35)
        return solution("""import sys
it=iter(map(int,sys.stdin.buffer.read().split()))
M=1000000007
for _ in range(next(it)):
 n,k,m=next(it),next(it),next(it)
 a=sorted((next(it),next(it)) for _ in range(m))
 if not m:
  print((pow(k-1,n,M)+(-1)**n*(k-1))%M)
  continue
 inv=pow(k,-1,M)
 a.append((a[0][0]+n,a[0][1]))
 ans=1
 for (x,c),(y,d) in zip(a,a[1:]):
  length=y-x
  sign=1-2*(length%2)
  ans=ans*((pow(k-1,length,M)-sign)*inv+sign*(c==d))%M
 print(ans)""", """
using L=long long; const L M=1000000007;
auto power=[&](L x,L n){L v=1;for(;n;n/=2,x=x*x%M)if(n%2)v=v*x%M;return v;};
int t;cin>>t;while(t--){
 L n,k,m;cin>>n>>k>>m;vector<pair<L,L>> a(m);
 for(auto &[x,y]:a)cin>>x>>y;
 L ans=1;
 if(!m){a.push_back({1,1});ans=k;m=1;}
 sort(a.begin(),a.end());a.push_back({a[0].first+n,a[0].second});
 L inv=power(k,M-2);
 for(int i=0;i<m;i++){
  L l=a[i+1].first-a[i].first,s=l%2?M-1:1;
  L v=(power(k-1,l)+M-s)%M*inv%M;
  if(a[i].second==a[i+1].second)v=(v+s)%M;
  ans=ans*v%M;
 }
 cout<<ans<<'\\n';
}""")
    if code == "vr_counting_paths":
        for _ in range(24):
            m, n = r.randint(3, 30), r.randint(3, 30)
            a, b = r.randint(2, m-1), r.randint(2, n-1)
            c, d = r.randint(a, m-1), r.randint(b, n-1)
            dp = [0, 1] + [0]*(n-1)
            for i in range(1, m+1):
                for j in range(1, n+1):
                    dp[j] = 0 if a <= i <= c and b <= j <= d else dp[j]+dp[j-1]
            add(f"{m} {n}\n{a} {b} {c} {d}", dp[n] % MOD, "1", 20)
        add("1 3\n1 2 1 2", 0, "1", 20)
        add("5 1\n3 1 4 1", 0, "1", 20)
        add("100000 100000\n1 100000 1 100000", (comb(199998, 99999)-1) % MOD, "2", 30)
        add("2000 2000\n1000 1000 1000 1000",
            (comb(3998,1999)-comb(1998,999)*comb(2000,1000)) % MOD, "2", 30)
        add("100000 100000\n1 2 99999 100000", 1, "3", 50)
        add("100000 100000\n2 2 99999 99999", 2, "3", 50)
        add("100000 100000\n2 1 2 100000", 0, "3", 50)
        return solution("""m,n=map(int,input().split())
a,b,c,d=map(int,input().split())
M=1000000007
f=[1]
for i in range(1,m+n):f.append(f[-1]*i%M)
g=[1]*(m+n)
g[-1]=pow(f[-1],-1,M)
for i in range(m+n-1,0,-1):g[i-1]=g[i]*i%M
def paths(x,y):
 return 0 if min(x,y)<0 else f[x+y]*g[x]*g[y]%M
v=paths(m-1,n-1)
for j in range(b,d+1):v-=paths(a-2,j-1)*paths(m-a,n-j)
for i in range(a,c+1):v-=paths(i-1,b-2)*paths(m-i,n-b)
print(v%M)""", """
int m,n,a,b,c,d;cin>>m>>n>>a>>b>>c>>d;
using L=long long;const L M=1000000007;
vector<L> f(m+n,1),g(m+n,1),inv(m+n,1);
for(int i=2;i<m+n;i++){
 inv[i]=M-M/i*inv[M%i]%M;f[i]=f[i-1]*i%M;g[i]=g[i-1]*inv[i]%M;
}
auto paths=[&](int x,int y){return f[x+y]*g[x]%M*g[y]%M;};
L res=0;
if(c<m)for(int j=1;j<b;j++)res=(res+paths(c-1,j-1)*paths(m-c-1,n-j))%M;
if(d<n)for(int i=1;i<a;i++)res=(res+paths(i-1,d-1)*paths(m-i,n-d-1))%M;
cout<<res;""")
    if code == "vr_counting_rec3":
        for _ in range(24):
            n, m = r.randint(2, 8), r.randint(2, 8)
            cells = r.sample(list(product(range(1,n+1), range(1,m+1))), r.randint(1, min(n*m, 12)))
            answer = sum(any(a <= x <= b and c <= y <= d for x,y in cells)
                         for a in range(1,n+1) for b in range(a,n+1)
                         for c in range(1,m+1) for d in range(c,m+1))
            group = min(3, len(cells))
            add(f"{n} {m} {len(cells)}\n" + "\n".join(f"{x} {y}" for x,y in cells),
                answer, str(group), 50 if group == 3 else 25)
        add("1 1 1\n1 1", 1, "1", 25)
        add("1000000000 1000000000 1\n1 1", 10**18 % MOD, "1", 25)
        add("1 10 2\n1 2\n1 9", 32, "2", 25)
        add("1000000000 1000000000 2\n1 1\n1000000000 1000000000", (2*10**18-1) % MOD, "2", 25)
        add("1 20 20\n" + "\n".join(f"1 {j}" for j in range(1,21)), 210, "3", 50)
        return solution("""n,m,k=map(int,input().split())
p=[tuple(map(int,input().split())) for _ in range(k)]
rows=[0]+sorted({x for x,y in p})+[n+1]
ans=0
for i in range(1,len(rows)-1):
 for j in range(i,len(rows)-1):
  last=v=0
  for y in sorted({y for x,y in p if rows[i]<=x<=rows[j]}):
   v+=(y-last)*(m-y+1)
   last=y
  ans+=(rows[i]-rows[i-1])*(rows[j+1]-rows[j])*v
print(ans%1000000007)""", """
using L=long long;const L M=1000000007;
L n,m,k;cin>>n>>m>>k;vector<pair<L,L>> p(k);
for(auto &[x,y]:p)cin>>x>>y;
L ans=0;
for(int mask=1;mask<(1<<k);mask++){
 L a=n,b=1,c=m,d=1;
 for(int t=mask;t;t&=t-1){
  auto [x,y]=p[__builtin_ctz(t)];
  a=min(a,x);b=max(b,x);c=min(c,y);d=max(d,y);
 }
 L v=a*(n-b+1)%M*c%M*(m-d+1)%M;
 ans+=(__builtin_parity(mask)?v:-v);
}
cout<<(ans%M+M)%M;""")
