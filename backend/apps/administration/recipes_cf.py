"""Codeforces pilot. Expected answers come from local oracles, not remote submissions."""
from string import ascii_lowercase, ascii_letters


def codeforces(code, r, add):
    intro, string, arr = "Nhập môn", "Xâu ký tự", "Mảng"
    if code == "4A":
        for w in [1, 2, 3, 4, 99, 100, *r.sample(range(5, 99), 18)]:
            add(w, "YES" if any((w-i)%2 == 0 for i in range(2, w, 2)) else "NO")
        return (intro, "", "Chia dưa", "Chia quả dưa nặng $w$ kg thành hai phần. Mỗi phần phải nặng một số nguyên dương chẵn kg.",
                "Một số nguyên $1 ≤ w ≤ 100$.", "In YES nếu chia được, ngược lại in NO.",
                "w=int(input())\nprint('YES' if w>2 and w%2==0 else 'NO')",
                'int w;cin>>w;cout<<(w>=4&&w%2==0?"YES":"NO");')
    if code == "71A":
        for n in [1, 100, *range(2, 22)]:
            words = ["".join(r.choices(ascii_lowercase, k=k)) for k in ([1, 10, 11, 100]+[r.randint(1, 100) for _ in range(n)])[:n]]
            add(str(n)+"\n"+"\n".join(words), "\n".join(
                w if len(w) <= 10 else w[0]+str(len(w[1:-1]))+w[-1] for w in words))
        return (string, "", "Viết tắt từ dài", "Với từ dài hơn 10 ký tự, giữ chữ đầu và cuối, thay phần giữa bằng số chữ bị bỏ. Các từ còn lại giữ nguyên.",
                "Dòng đầu là $1 ≤ n ≤ 100$. Mỗi dòng sau là một từ gồm 1 đến 100 chữ cái Latin thường.",
                "In mỗi kết quả trên một dòng.", "for _ in range(int(input())):\n w=input()\n print(w if len(w)<11 else f'{w[0]}{len(w)-2}{w[-1]}')",
                "int n;string s;cin>>n;while(cin>>s){if(s.size()>10)cout<<s.front()<<s.size()-2<<s.back();else cout<<s;cout<<endl;}")
    if code == "231A":
        for n in [1, 1000, *range(2, 22)]:
            a = [r.randrange(8) for _ in range(n)]
            add(str(n)+"\n"+"\n".join(" ".join(f"{v:03b}") for v in a), sum(v in (3, 5, 6, 7) for v in a))
        return (intro, "", "Quyết định của đội", "Đội giải một bài khi ít nhất hai trong ba người tin rằng mình biết cách giải.",
                "Dòng đầu là số bài $1 ≤ n ≤ 1000$. Mỗi bài có một dòng gồm ba số 0 hoặc 1. Số 1 biểu thị sự tự tin.",
                "In số bài đội quyết định giải.", "print(sum(sum(map(int,input().split()))>=2 for _ in range(int(input()))))",
                "int n,a,b,c,s=0;cin>>n;while(cin>>a>>b>>c)s+=(a+b+c>=2);cout<<s;")
    if code == "158A":
        for n in [1, 50, *range(2, 22)]:
            a = sorted(r.choices(range(101), k=n), reverse=True) if n != 1 else [0]
            k = r.randint(1, n)
            add(f"{n} {k}\n"+" ".join(map(str, a)), sum(v>0 and v>=a[k-1] for v in a))
        return (arr, "", "Vào vòng tiếp theo", "Người có điểm dương và không thấp hơn điểm người xếp thứ $k$ được đi tiếp.",
                "Dòng đầu gồm $1 ≤ k ≤ n ≤ 50$, theo thứ tự $n,k$. Dòng sau có $n$ điểm nguyên từ 0 đến 100 theo thứ tự không tăng.",
                "In số người đi tiếp.", "n,k=map(int,input().split())\na=list(map(int,input().split()))\nprint(sum(v>=max(1,a[k-1]) for v in a))",
                "int n,k,x,b=0,s=0;cin>>n>>k;for(int i=1;i<=n;i++){cin>>x;if(i==k)b=x;s+=(x>0&&x>=b);}cout<<s;")
    if code == "50A":
        for m,n in [(1,1), (1,2), (15,16), (16,16), *r.sample([(i,j) for i in range(2,15) for j in range(i,16)], 20)]:
            add(f"{m} {n}", (n//2)*m+(n%2)*(m//2))
        return (intro, "", "Lát bảng domino", "Đặt nhiều nhất bao nhiêu quân $1×2$ lên bảng $m×n$? Có thể xoay quân, các quân nằm trọn trong bảng và không chồng nhau.",
                "Hai số nguyên $1 ≤ m ≤ n ≤ 16$.", "In số quân tối đa.", "a,b=map(int,input().split())\nprint(a*b//2)",
                "int a,b;cin>>a>>b;cout<<a*b/2;")
    if code == "282A":
        for n in [1, 150, *range(2, 22)]:
            ops = r.choices(["X++", "++X", "--X", "X--"], k=n)
            add(str(n)+"\n"+"\n".join(ops), 2*sum("+" in x for x in ops)-n)
        return (intro, "", "Giá trị sau các lệnh", "Ban đầu $X=0$. Lệnh X++ hoặc ++X tăng X lên 1. Lệnh X-- hoặc --X giảm X đi 1.",
                "Dòng đầu là $1 ≤ n ≤ 150$. Sau đó là $n$ dòng lệnh.", "In giá trị cuối cùng của X.",
                "print(sum(1 if '+' in input() else -1 for _ in range(int(input()))))",
                "int n,x=0;string s;cin>>n;while(cin>>s)x+=s[1]=='+'?1:-1;cout<<x;")
    if code == "263A":
        for i in range(25):
            add("\n".join(" ".join(str(int(j==i)) for j in range(k,k+5)) for k in range(0,25,5)),
                abs(i//5-2)+abs(i%5-2))
        return (arr, "", "Đưa số 1 vào giữa", "Mỗi bước đổi chỗ hai hàng kề nhau hoặc hai cột kề nhau. Hãy đưa số 1 vào ô trung tâm.",
                "Ma trận $5×5$ có một số 1 và 24 số 0, mỗi hàng trên một dòng.", "In số bước ít nhất.",
                "for i in range(5):\n a=input().split()\n if '1' in a:print(abs(i-2)+abs(a.index('1')-2))",
                "int x;for(int i=-2;i<=2;i++)for(int j=-2;j<=2;j++){cin>>x;if(x)cout<<abs(i)+abs(j);}")
    if code == "112A":
        for n in [1, 100, *range(2, 22)]:
            a = "".join(r.choices(ascii_letters, k=n))
            b = a.swapcase() if n%3==0 else "".join(r.choices(ascii_letters, k=n))
            add(a+"\n"+b, (a.lower()>b.lower())-(a.lower()<b.lower()))
        return (string, "", "So sánh hai xâu", "So sánh theo thứ tự từ điển, bỏ qua khác biệt giữa chữ hoa và chữ thường.",
                "Hai dòng chứa hai xâu Latin cùng độ dài từ 1 đến 100.", "In -1 nếu xâu đầu nhỏ hơn, 1 nếu lớn hơn và 0 nếu bằng nhau.",
                "a,b=input().upper(),input().upper()\nprint(0 if a==b else -1 if a<b else 1)",
                "string a,b;cin>>a>>b;for(char &x:a)x=tolower(x);for(char &x:b)x=tolower(x);cout<<((a>b)-(a<b));")
    if code == "339A":
        for n in [1, 50, *range(2, 22)]:
            a = r.choices("123", k=n)
            add("+".join(a), "+".join(sorted(a)))
        return (string, "counting-sort", "Sắp xếp phép cộng", "Sắp các số hạng theo thứ tự không giảm.",
                "Biểu thức dài 1 đến 100 ký tự, chỉ gồm các số 1, 2, 3 nối bằng dấu +, không có khoảng trắng.",
                "In lại biểu thức đã sắp xếp.", "print('+'.join(sorted(input().split('+'))))",
                "string s;cin>>s;bool d=false;for(char c='1';c<='3';c++)for(char x:s)if(x==c){if(d)cout<<'+';cout<<c;d=true;}")
    if code == "281A":
        for n in [1, 1000, *range(2, 22)]:
            s = "".join(r.choices(ascii_letters, k=n))
            add(s, s[0].upper()+s[1:])
        return (string, "", "Viết hoa chữ đầu", "Đổi ký tự đầu tiên thành chữ hoa và giữ nguyên phần còn lại.",
                "Một từ gồm 1 đến 1000 chữ cái Latin hoa hoặc thường.", "In từ sau khi biến đổi.",
                "s=input()\nprint(s[:1].upper()+s[1:])", "string s;cin>>s;s[0]=toupper(s[0]);cout<<s;")
