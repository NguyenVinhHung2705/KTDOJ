"""Deterministic, locally authored fixtures. No code fetched from a task page."""
from itertools import groupby, accumulate
from random import Random

from .recipes_vnoj import vietnamese

INTRO, NUM, ARR, STR = "Nhập môn", "Số học", "Mảng", "Xâu ký tự"
SEARCH, DP = "Sắp xếp và tìm kiếm", "Quy hoạch động"
MOD = 10**9 + 7


def line(values):
    return " ".join(map(str, values))


def cses(code, r, add):
    if code == "1068":
        for n in [1, 2, 3, 27, 10**6, *r.sample(range(30, 999999), 16)]:
            seq = [n]
            while seq[-1] > 1:
                x = seq[-1]
                seq.append(3*x+1 if x % 2 else x//2)
            add(n, line(seq))
        return (INTRO, "", "Dãy Collatz", "Khi $n$ chẵn, chia đôi nó. Khi $n$ lẻ, thay nó bằng $3n+1$. Dừng tại 1.",
                "Một số nguyên $1 ≤ n ≤ 10^6$.", "In dãy từ giá trị ban đầu đến 1, cách nhau bằng dấu cách.",
                "n=int(input())\nwhile n!=1:\n print(n,end=' ')\n n=n//2 if n%2==0 else 3*n+1\nprint(1)",
                "long long n;cin>>n;while(n!=1){cout<<n<<' ';n=n%2?3*n+1:n/2;}cout<<1;")
    if code == "1083":
        for n in [2, *range(3, 21), 200000]:
            a = list(range(1, n+1))
            missing = a.pop(1 if n == 2 else r.randrange(n))
            r.shuffle(a)
            add(f"{n}\n{line(a)}", missing)
        add("2\n2", 1)
        return (NUM, "", "Số còn thiếu", "Trong các số từ 1 đến $n$, đúng một số bị loại. Hãy tìm số đó.",
                "Dòng đầu là $2 ≤ n ≤ 2·10^5$. Dòng sau có $n-1$ số khác nhau thuộc $[1,n]$.",
                "In số bị loại.", "n=int(input())\nprint(n*(n+1)//2-sum(map(int,input().split())))",
                "int n,x,s=0;cin>>n;for(int i=1;i<=n;i++)s^=i;while(cin>>x)s^=x;cout<<s;")
    if code == "1069":
        for s in ["A", "AT", "G"*10**6, "ACGT"*250, "ATTTAACCC", *["".join(r.choices("ACGT", k=i)) for i in range(6, 23)]]:
            add(s, max(len(list(g)) for _, g in groupby(s)))
        return (STR, "", "Đoạn ADN lặp", "Tìm đoạn liên tiếp dài nhất chỉ gồm một loại ký tự.",
                "Một chuỗi gồm A, C, G, T, độ dài từ 1 đến $10^6$.", "In độ dài lớn nhất.",
                "prev=''\nb=k=0\nfor c in input():\n k=k+1 if c==prev else 1\n b=max(b,k)\n prev=c\nprint(b)",
                "string s;cin>>s;int b=0,k=0;char p=0;for(char c:s){k=c==p?k+1:1;p=c;b=max(b,k);}cout<<b;")
    if code in ("1094", "1621", "1643"):
        signed = code == "1643"
        arrays = [[1], [7]*8, list(range(50, 0, -1)), [10**9]*200000, [10**9, 1]*100000]
        if signed:
            arrays.extend([[-10**9, -1, -5], [0, 0], [-4, 6, -2, 6, -3]])
        for a in arrays + [[r.randint(-99 if signed else 1, 99) for _ in range(i)] for i in range(3, 21)]:
            if signed:
                ans = (sum(a) if len(a) > 100 else
                       max(sum(a[i:j]) for i in range(len(a)) for j in range(i+1, len(a)+1)))
            elif code == "1094":
                ans = sum(accumulate(a, max)) - sum(a)
            else:
                ans = len(set(a))
            add(f"{len(a)}\n{line(a)}", ans)
        fmt = "Dòng đầu là $1 ≤ n ≤ 2·10^5$. Dòng sau có $n$ số nguyên "
        if signed:
            return (DP, "max-subarray", "Tổng đoạn con lớn nhất", "Chọn một đoạn liên tiếp không rỗng sao cho tổng lớn nhất.",
                    fmt+"có trị tuyệt đối không quá $10^9$.", "In tổng lớn nhất.",
                    "input()\na=list(map(int,input().split()))\nb=s=a[0]\nfor x in a[1:]:\n s=max(x,s+x)\n b=max(b,s)\nprint(b)",
                    "long long n,x,s=0,m=0,b=LLONG_MIN;cin>>n;while(cin>>x){s+=x;b=max(b,s-m);m=min(m,s);}cout<<b;")
        if code == "1094":
            return (ARR, "", "Biến đổi dãy không giảm", "Mỗi bước tăng một phần tử lên 1. Cần ít nhất bao nhiêu bước để dãy không giảm?",
                    fmt+"thuộc $[1,10^9]$.", "In số bước ít nhất.",
                    "input()\nb=s=0\nfor x in map(int,input().split()):\n b=max(b,x)\n s+=b-x\nprint(s)",
                    "long long n,x,b=0,s=0;cin>>n;while(cin>>x){b=max(b,x);s+=b-x;}cout<<s;")
        return (SEARCH, "remove-duplicates-sorted", "Đếm giá trị phân biệt", "Đếm số giá trị khác nhau trong dãy.",
                fmt+"thuộc $[1,10^9]$.", "In số giá trị phân biệt.", "input()\nprint(len(set(input().split())))",
                "int n;cin>>n;vector<int>a(n);for(auto &x:a)cin>>x;sort(a.begin(),a.end());cout<<unique(a.begin(),a.end())-a.begin();")
    if code in ("1617", "1618"):
        bit = code == "1617"
        bound = 10**6 if bit else 10**9
        for n in [1, 2, 4, 5, 10, 24, 25, 125, 625, bound, *r.sample(range(1000, bound), 12)]:
            add(n, (1 << n) % MOD if bit else sum(n//(5**j) for j in range(1, 15)))
        if bit:
            return (NUM, "binary-exponentiation", "Đếm chuỗi bit", "Có bao nhiêu chuỗi chỉ gồm 0 và 1 có độ dài $n$?",
                    "Một số nguyên $1 ≤ n ≤ 10^6$.", "In kết quả theo môđun $10^9+7$.", "print(pow(2,int(input()),1000000007))",
                    "int n;cin>>n;long long b=2,v=1;for(;n;n/=2,b=b*b%1000000007)if(n&1)v=v*b%1000000007;cout<<v;")
        return (NUM, "", "Số chữ số 0 tận cùng", "Đếm các chữ số 0 liên tiếp ở cuối biểu diễn thập phân của $n!$.",
                "Một số nguyên $1 ≤ n ≤ 10^9$.", "In số chữ số 0 tìm được.",
                "n=int(input())\ns=0\nwhile n:\n n//=5\n s+=n\nprint(s)",
                "long long n,s=0;cin>>n;for(long long d=5;d<=n;d*=5)s+=n/d;cout<<s;")
    if code in ("1634", "1635"):
        least = code == "1634"
        for a, x in [([2], 1), ([1], 10**6), ([2, 3, 5], 9), ([2, 4], 59),
                     *((r.sample(range(1, 12), i%8+1), i) for i in range(11, 29))]:
            if x == 10**6:
                ans = x if least else 1
            elif least:
                reachable = {0}
                ans = -1
                for k in range(1, x+1):
                    reachable = {z+c for z in reachable for c in a if z+c <= x}
                    if x in reachable:
                        ans = k
                        break
            else:
                ways = [1]+[0]*x
                for i in range(x):
                    for c in a:
                        if i+c <= x:
                            ways[i+c] += ways[i]
                ans = ways[x] % MOD
            add(f"{len(a)} {x}\n{line(a)}", ans)
        fmt = "Dòng đầu là $1 ≤ n ≤ 100$ và $1 ≤ x ≤ 10^6$. Dòng sau có $n$ mệnh giá khác nhau thuộc $[1,10^6]$."
        py = "n,x=map(int,input().split())\na=list(map(int,input().split()))\n"
        cpp = "int n,x;cin>>n>>x;vector<int>a(n);for(int &v:a)cin>>v;"
        if least:
            return (DP, "coin-change", "Đổi tiền ít đồng nhất", "Dùng tùy ý số đồng mỗi mệnh giá để đạt đúng tổng $x$ với ít đồng nhất.",
                    fmt, "In số đồng ít nhất hoặc -1 nếu không thể.",
                    py+"d=[0]+[x+1]*x\nfor c in a:\n for i in range(c,x+1):d[i]=min(d[i],1+d[i-c])\nprint(d[x] if d[x]<=x else -1)",
                    cpp+"vector<int>d(x+1,x+1);d[0]=0;for(int i=1;i<=x;i++)for(int c:a)if(i>=c)d[i]=min(d[i],d[i-c]+1);cout<<(d[x]>x?-1:d[x]);")
        return (DP, "", "Đếm dãy đồng xu", "Đếm các dãy mệnh giá có tổng $x$. Có thể dùng lại đồng xu. Thứ tự khác nhau được tính riêng.",
                fmt, "In số dãy theo môđun $10^9+7$.",
                py+"d=[1]\nfor i in range(1,x+1):d.append(sum(d[i-c] for c in a if c<=i)%1000000007)\nprint(d[x])",
                cpp+"vector<int>d(x+1);d[0]=1;for(int i=0;i<x;i++)for(int c:a)if(i+c<=x)d[i+c]=(d[i+c]+d[i])%1000000007;cout<<d[x];")


def build(provider, code):
    from .recipes_cf import codeforces
    cases = {}

    def add(data, answer, batch="", weight=1):
        value = str(data).rstrip("\n")+"\n"
        cases[value] = dict(input=value, output=str(answer).rstrip("\n")+"\n",
                            sample=False, weight=weight, origin="generated")
        if batch:
            cases[value]["batch"] = batch

    if provider == "vnoj" and code == "vnoicup26_r2_a":
        from . import cut_numbers
        profile = cut_numbers.build(Random(provider+code), add)
        return profile, list(cases.values())
    fn = {"cses": cses, "cf": codeforces, "vnoj": vietnamese}.get(provider)
    record = fn(code, Random(provider+code), add) if fn else None
    if not record:
        return {}, []
    topic, slug, title, desc, inp, out, py, cpp = record
    profile = dict(topic=topic, algorithm=slug, reference=py+"\n",
                   alternate="#include <bits/stdc++.h>\nusing namespace std;\nint main(){\n"+cpp+"\n}\n" if cpp else "",
                   difficulty="Trung bình" if topic == DP or provider == "vnoj" else "Dễ")
    if title:
        profile.update(title=title, statement=desc, input_format=inp, output_format=out)
    if cases and all(t.get("batch") for t in cases.values()):
        profile["scoring"] = "subtasks"
    return profile, list(cases.values())
