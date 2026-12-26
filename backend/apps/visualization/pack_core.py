"""Paired statements for data structures, arithmetic, geometry and games."""
from textwrap import dedent

SPECS = {}


def add(i, sample, edge, rule, intro, cost, valid, rows):
    """Each row pairs Python and C++17. An optional third column marks a teaching step."""
    py, cpp = [], []
    for n, row in enumerate(dedent(rows).strip("\n").splitlines()):
        if not row.strip():
            continue
        left, right, *label = row.strip().split("~")
        prefix = "  " * (len(row)-len(row.lstrip()))
        tag = f"s{n}"
        if left:
            py.append(prefix + left + ("  #@"+tag+" "+label[0] if label else ""))
        if right:
            cpp.append(prefix + right + ("  //@"+tag if label else ""))
    time, space = cost.split()
    SPECS[i] = dict(sample=sample, edge=edge, rule=rule, intro=intro, time=f"O({time})",
                    space=f"O({space})", valid=valid, py="\n".join(py), cpp="\n".join(cpp))


arr = "Nhập từ 1 đến 24 số nguyên."
any_array = lambda a: True
for number, pop, direction, idea in [
    (45, "pop", "back", "Ngăn xếp lấy phần tử vào sau cùng ra trước. Dùng để hoàn tác theo thứ tự ngược."),
    (46, "popleft", "front", "Hàng đợi phục vụ phần tử đến trước. Dùng khi xử lý các yêu cầu theo thứ tự."),
    (47, "popleft", "front", "Deque cho phép thêm ở cả hai đầu. Đưa số âm vào đầu, số còn lại vào cuối rồi đọc từ trái sang phải."),
]:
    push = """if x < 0:~if (x < 0) {~Kiểm tra dấu để chọn đầu chèn.
    q.appendleft(x)~q.push_front(x);~Thêm vào đầu.
  else:~} else {
    q.append(x)~q.push_back(x);~Thêm vào cuối.
  ~}""" if number == 47 else "q.append(x)~q.push_back(x);~Thêm phần tử vào cuối."
    add(number, [4,-2,8,-5,3], [0], arr, idea, "n n", any_array, f"""
from collections import deque~
q = deque()~deque<int> q;
for x in a:~for (int x : a) {{
  {push}
~}}
while q:~while (!q.empty()) {{
  print(q.{pop}(), end=' ')~cout << q.{direction}() << ' '; q.pop_{direction}();~Lấy phần tử ở {'cuối' if number == 45 else 'đầu'} và in giá trị.
~}}
""")

add(48,[2,1,5,3,7],[3,3,1],arr,"Giữ chỉ số chưa tìm được đáp án trong ngăn xếp giảm dần. In giá trị lớn hơn đầu tiên bên phải hoặc −1.","n n",any_array,"""
n = len(a)~int n = a.size();
st, ans = [], [-1]*n~vector<int> st, ans(n,-1);
for i in range(n):~for (int i=0; i<n; ++i) {
  while st and a[st[-1]] < a[i]:~while (!st.empty() && a[st.back()] < a[i]) {~So sánh với đỉnh ngăn xếp.
    ans[st.pop()] = a[i]~ans[st.back()] = a[i]; st.pop_back();~Ghi đáp án và bỏ chỉ số đã xử lý.
  ~}
  st.append(i)~st.push_back(i);~Chờ giá trị lớn hơn bên phải.
~}
print(*ans)~for (int x:ans) cout << x << ' ';~Đọc các đáp án theo thứ tự ban đầu.
""")

add(49,[7,3],[1,2],"Nhập số người n (1–24) và bước đếm k (1–99).","Loại mỗi người thứ k trong vòng tròn. Dãy in ra là thứ tự rời vòng, người cuối cùng thắng.","n² n",lambda a:len(a)==2 and 1<=a[0]<=24 and 1<=a[1]<=99,"""
n, k = a~int n=a[0], k=a[1];
q = list(range(1,n+1))~vector<int> q(n); iota(q.begin(),q.end(),1);
i = 0~int i=0;
while q:~while (!q.empty()) {
  i = (i+k-1) % len(q)~i=(i+k-1)%q.size();~Đếm vòng đến người thứ k.
  print(q.pop(i),end=' ')~cout << q[i] << ' '; q.erase(q.begin()+i);~Loại người này và tiếp tục ở vị trí vừa trống.
~}
""")

add(50,[1,2,-2,1,-1,-1],[1,-2],"Dùng 1, 2, 3 cho ( [ { và −1, −2, −3 cho dấu đóng tương ứng.","Ngăn xếp lưu các dấu mở chưa khớp. In 1 khi mọi cặp hợp lệ, ngược lại in 0.","n n",lambda a:all(1<=abs(x)<=3 for x in a),"""
st = []~vector<int> st;
for x in a:~for (int x:a) {
  if x > 0:~if (x>0) {~Phân biệt dấu mở và dấu đóng.
    st.append(x)~st.push_back(x);
  else:~} else {
    if not st or st[-1] != -x:~if (st.empty() || st.back()!=-x) {~Kiểm tra dấu mở gần nhất.
      print(0); return~cout << 0; return;~Dấu đóng không khớp.
    ~}
    st.pop()~st.pop_back();~Bỏ cặp đã khớp.
  ~}
~}
print(int(not st))~cout << st.empty();~Kiểm tra còn dấu mở hay không.
""")

add(51,[3,1,3,-1,-3,5,3,6,7],[1,4],"Nhập k rồi dãy số có ít nhất k phần tử, k ≥ 1.","Duy trì hàng đợi hai đầu theo giá trị giảm dần. Phần tử đầu cho biết cực đại mỗi cửa sổ.","n k",lambda a:1<=a[0]<len(a),"""
from collections import deque~
k, a = a[0], a[1:]~int k=a[0]; a.erase(a.begin());
q = deque()~deque<int> q;
for i,x in enumerate(a):~for (int i=0; i<(int)a.size(); ++i) {
  ~int x=a[i];
  if q and q[0] <= i-k:~if (!q.empty() && q.front()<=i-k) {~Kiểm tra biên trái cửa sổ.
    q.popleft()~q.pop_front();
  ~}
  while q and a[q[-1]] <= x:~while (!q.empty() && a[q.back()]<=x) {
    q.pop()~q.pop_back();~Bỏ các ứng viên nhỏ hơn hoặc bằng x.
  ~}
  q.append(i)~q.push_back(i);~Thêm chỉ số mới.
  if i >= k-1:~if (i>=k-1) {
    print(a[q[0]],end=' ')~cout << a[q.front()] << ' ';~In cực đại của cửa sổ.
  ~}
~}
""")

interval = "Nhập L R rồi dãy số. Chỉ số tính từ 0, 0 ≤ L ≤ R < độ dài dãy."
def valid_range(a):
    return len(a)>=3 and 0<=a[0]<=a[1]<len(a)-2


bounds = """
l, r, a = a[0], a[1], a[2:]~int l=a[0], r=a[1]; a.erase(a.begin(),a.begin()+2);
n = len(a)~int n=a.size();
"""
add(52,[1,4,6,4,8,1,3,9],[0,0,7],interval,"Bảng thưa lưu cực tiểu của các đoạn dài lũy thừa hai. Truy vấn min bằng hai đoạn có thể chồng nhau trong O(1).","n·log(n) n·log(n)",valid_range,bounds+"""
dp = [a[:]]~vector<vector<int>> dp{a};
h = 1~int h=1;
while 2*h <= n:~while (2*h<=n) {
  row = []~vector<int> row;
  for i in range(n-2*h+1):~for (int i=0;i+2*h<=n;i++) {
    row.append(min(dp[-1][i],dp[-1][i+h]))~row.push_back(min(dp.back()[i],dp.back()[i+h]));~Ghép hai nửa để tìm giá trị nhỏ nhất.
  ~}
  dp.append(row); h *= 2~dp.push_back(row); h*=2;~Lưu tầng mới.
~}
k = (r-l+1).bit_length()-1~int k=31-__builtin_clz(r-l+1);
print(min(dp[k][l],dp[k][r-(1<<k)+1]))~cout << min(dp[k][l],dp[k][r-(1<<k)+1]);~Dùng hai khối che kín đoạn truy vấn.
""")

add(53,[6,0,1,2,3,1,2,4,5],[1],"Nhập n (1–16) rồi các cặp đỉnh u v từ 0 đến n−1.","Nối các tập theo kích thước, nén đường đi khi tìm gốc. In đại diện của mỗi đỉnh.","(n+m)·α(n) n",lambda a:len(a)%2==1 and 1<=a[0]<=16 and all(0<=x<a[0] for x in a[1:]),"""
n = a[0]~int n=a[0];
parent = list(range(n))~vector<int> parent(n); iota(parent.begin(),parent.end(),0);
size = [1]*n~vector<int> sz(n,1);
def root(x):~auto root=[&](int x) {
  while parent[x]!=x:~while (parent[x]!=x) {
    parent[x]=parent[parent[x]]~parent[x]=parent[parent[x]];~Nén đường đi qua ông của đỉnh.
    x=parent[x]~x=parent[x];
  ~}
  return x~return x;
~};
for i in range(1,len(a),2):~for (int i=1;i<(int)a.size();i+=2) {
  u,v=root(a[i]),root(a[i+1])~int u=root(a[i]),v=root(a[i+1]);~Tìm hai đại diện.
  if u!=v:~if (u!=v) {
    if size[u]<size[v]: u,v=v,u~if (sz[u]<sz[v]) swap(u,v);
    parent[v]=u; size[u]+=size[v]~parent[v]=u; sz[u]+=sz[v];~Gắn tập nhỏ vào tập lớn.
  ~}
~}
for x in range(n):~for (int x=0;x<n;x++) {
  print(root(x),end=' ')~cout << root(x) << ' ';~Tìm đại diện sau khi hợp.
~}
""")

add(54,[1,3,2,8,1,6,5],[0,0,-1],interval,"Cây phân đoạn lưu tổng ở mỗi nút. Sau khi dựng cây, tổng đoạn kín được tính trong O(log n).","n n",valid_range,bounds+"""
tree = [0]*n+a~vector<int> tree(n); tree.insert(tree.end(),a.begin(),a.end());
for i in range(n-1,0,-1):~for (int i=n-1;i>0;i--) {
  tree[i]=tree[2*i]+tree[2*i+1]~tree[i]=tree[2*i]+tree[2*i+1];~Cộng hai nút con.
~}
l+=n; r+=n; ans=0~l+=n; r+=n; int ans=0;
while l<=r:~while (l<=r) {
  if l%2:~if (l%2) {~Kiểm tra nút biên trái.
    ans+=tree[l]; l+=1~ans+=tree[l++];
  ~}
  if r%2==0:~if (r%2==0) {~Kiểm tra nút biên phải.
    ans+=tree[r]; r-=1~ans+=tree[r--];
  ~}
  l//=2; r//=2~l/=2; r/=2;~Đi lên tầng cha.
~}
print(ans)~cout << ans;~In tổng đoạn.
""")

add(55,[1,4,4,2,7,1,3],[0,0,5],interval,"Cây Fenwick dùng bit thấp nhất để cập nhật và tính tổng tiền tố trong O(log n). Lấy hiệu hai tổng để có tổng đoạn.","n·log(n) n",valid_range,bounds+"""
bit = [0]*(n+1)~vector<int> bit(n+1);
for i in range(n):~for (int i=0;i<n;i++) {
  j=i+1~int j=i+1;
  while j<=n:~while (j<=n) {
    bit[j]+=a[i]~bit[j]+=a[i];~Cập nhật khối chứa phần tử.
    j+=j&-j~j+=j&-j;
  ~}
~}
def prefix(j):~auto prefix=[&](int j) {
  s=0~int s=0;
  while j>0:~while (j>0) {
    s+=bit[j]~s+=bit[j];~Cộng khối tương ứng bit thấp nhất.
    j-=j&-j~j-=j&-j;
  ~}
  return s~return s;
~};
ans=prefix(r+1)-prefix(l)~int ans=prefix(r+1)-prefix(l);
print(ans)~cout << ans;~Lấy hiệu hai tổng tiền tố.
""")

add(56,[30,10,20,50,40,70],[1],"Nhập tối đa 15 khóa khác nhau.","Cây AVL giữ chênh lệch độ cao hai nhánh không quá 1. Sau mỗi lần chèn, xoay nhánh mất cân bằng. In thứ tự duyệt trước.","n·log(n) n",lambda a:len(set(a))==len(a)<=15,"""
n=len(a)~int n=a.size();
child=[[-1,-1] for _ in a]~vector<vector<int>> child(n,vector<int>(2,-1));
h=[1]*n~vector<int> h(n,1);
def height(u):~auto height=[&](int u) {
  return h[u] if u>=0 else 0~return u<0?0:h[u];
~};
def update(u):~auto update=[&](int u) {
  h[u]=1+max(height(child[u][0]),height(child[u][1]))~h[u]=1+max(height(child[u][0]),height(child[u][1]));~Cập nhật chiều cao.
~};
def rotate(u,d):~auto rotate=[&](int u,int d) {
  v=child[u][d]~int v=child[u][d];~Chọn con làm gốc mới của nhánh.
  child[u][d]=child[v][1-d]~child[u][d]=child[v][1-d];
  child[v][1-d]=u~child[v][1-d]=u;
  update(u); update(v)~update(u); update(v);
  return v~return v;~Hoàn tất phép xoay.
~};
def insert(u,i):~function<int(int,int)> insert=[&](int u,int i) {
  if u<0: return i~if (u<0) return i;
  d=int(a[i]>a[u])~int d=a[i]>a[u];~Chọn nhánh theo thứ tự khóa.
  v=insert(child[u][d],i)~int v=insert(child[u][d],i);
  child[u][d]=v~child[u][d]=v;
  update(u)~update(u);
  if height(v)-height(child[u][1-d])>1:~if (height(v)-height(child[u][1-d])>1) {~Kiểm tra mất cân bằng.
    if (a[i]>a[v])!=d:~if ((a[i]>a[v])!=d) {
      child[u][d]=rotate(v,1-d)~child[u][d]=rotate(v,1-d);
    ~}
    return rotate(u,d)~return rotate(u,d);
  ~}
  return u~return u;
~};
root=-1~int root=-1;
for i in range(n):~for (int i=0;i<n;i++) {
  root=insert(root,i)~root=insert(root,i);~Chèn khóa tiếp theo.
~}
def visit(u):~function<void(int)> visit=[&](int u) {
  if u<0: return~if (u<0) return;
  print(a[u],end=' ')~cout << a[u] << ' ';~Đọc khóa trước hai cây con.
  visit(child[u][0]); visit(child[u][1])~visit(child[u][0]); visit(child[u][1]);
~};
visit(root)~visit(root);
""")

add(57,[3,6,2,9,4,8],[1],arr,"Chèn từng phần tử vào đống cực đại, đẩy lên nếu lớn hơn cha. In đống theo từng tầng.","n·log(n) n",any_array,"""
heap=[]~vector<int> heap;
for x in a:~for (int x:a) {
  heap.append(x)~heap.push_back(x);~Thêm nút lá.
  i=len(heap)-1~int i=heap.size()-1;
  while i>0:~while (i>0) {
    p=(i-1)//2~int p=(i-1)/2;
    if heap[p]>=heap[i]: break~if (heap[p]>=heap[i]) break;~Kiểm tra thứ tự cha và con.
    heap[p],heap[i]=heap[i],heap[p]~swap(heap[p],heap[i]);~Đưa số lớn hơn lên trên.
    i=p~i=p;
  ~}
~}
print(*heap)~for (int x:heap) cout << x << ' ';~Đọc đống cực đại.
""")

add(58,[4,1,8,6],[9],arr,"Dùng chỉ số thay cho con trỏ. Chèn vào đầu danh sách liên kết đơn rồi duyệt để in thứ tự đảo.","n n",any_array,"""
head=-1~int head=-1;
nxt=[]~vector<int> nxt;
for i in range(len(a)):~for (int i=0;i<(int)a.size();++i) {
  nxt.append(head)~nxt.push_back(head);~Nối nút mới với đầu cũ.
  head=i~head=i;~Đổi đầu danh sách.
~}
while head!=-1:~while (head!=-1) {
  print(a[head],end=' ')~cout << a[head] << ' ';~Đọc giá trị đang trỏ tới.
  head=nxt[head]~head=nxt[head];~Đi theo liên kết.
~}
""")

add(59,[5,2,7,9,12,4,11],[1,0],"Nhập số ngăn m (1–12) rồi các khóa.","Băm khóa theo phần dư, ghép các khóa cùng ngăn thành một chuỗi. In số khóa của từng ngăn.","n+m n+m",lambda a:len(a)>1 and 1<=a[0]<=12,"""
m=a[0]~int m=a[0];
table=[[] for _ in range(m)]~vector<vector<int>> table(m);
for i in range(1,len(a)):~for (int i=1;i<(int)a.size();i++) {
  x=a[i]~int x=a[i];
  j=x%m~int j=(x%m+m)%m;~Xác định ngăn từ phần dư không âm.
  table[j].append(x)~table[j].push_back(x);~Thêm khóa vào cuối chuỗi.
~}
for row in table:~for (auto &row:table) {
  print(len(row),end=' ')~cout << row.size() << ' ';~Đếm số khóa trong ngăn.
~}
""")


def scalar(i,n,edge,lo,hi,idea,cost,rows):
    add(i,[n],[edge],f"Nhập một số nguyên n từ {lo} đến {hi}.",idea,cost,
        lambda a:len(a)==1 and lo<=a[0]<=hi, "n=a[0]~int n=a[0];\n"+dedent(rows))


scalar(60,37,1,0,999,"Thử các ước đến căn bậc hai. In 1 nếu n nguyên tố, ngược lại in 0.","√n 1","""
d=2~int d=2;
while d*d<=n:~while (d*d<=n) {
  if n%d==0:~if (n%d==0) {~Kiểm tra ước đang xét.
    print(0); return~cout << 0; return;~Đã tìm thấy ước.
  ~}
  d+=1~++d;
~}
print(int(n>=2))~cout << (n>=2);~Kiểm tra điều kiện n ít nhất bằng 2.
""")

scalar(61,28,2,2,100,"Đánh dấu hợp số từ bình phương mỗi số nguyên tố. In các số nguyên tố không vượt n.","n·log(log(n)) n","""
prime=[0,0]+[1]*(n-1)~vector<int> prime(n+1,1); prime[0]=prime[1]=0;
for i in range(2,n+1):~for (int i=2;i<=n;i++) {
  if prime[i]:~if (prime[i]) {~Xét số chưa bị loại.
    print(i,end=' ')~cout << i << ' ';
    for j in range(i*i,n+1,i):~for (int j=i*i;j<=n;j+=i) {
      prime[j]=0~prime[j]=0;~Gạch bội của số nguyên tố.
    ~}
  ~}
~}
""")

add(62,[2,4,0,1,1],[1],arr,"MEX là số nguyên không âm nhỏ nhất còn thiếu. Chỉ cần đánh dấu các giá trị từ 0 đến n.","n n",any_array,"""
n=len(a)~int n=a.size();
seen=[0]*(n+1)~vector<int> seen(n+1);
for x in a:~for (int x:a) {
  if 0<=x<=n: seen[x]=1~if (0<=x && x<=n) seen[x]=1;~Đánh dấu nếu trong miền cần xét.
~}
i=0~int i=0;
while seen[i]:~while (seen[i]) {
  i+=1~++i;~Bỏ qua số đã xuất hiện.
~}
print(i)~cout << i;~Đọc số đầu tiên chưa có.
""")

add(63,[3,8,4,3,7,1],[1,5],"Nhập k từ 1 đến n rồi n số.","Quickselect phân hoạch quanh chốt và chỉ xét nửa chứa hạng k. Trung bình O(n), cận xấu nhất bên dưới.","n² 1",lambda a:1<=a[0]<len(a),"""
k,a=a[0]-1,a[1:]~int k=a[0]-1; a.erase(a.begin());
l,r=0,len(a)-1~int l=0,r=a.size()-1;
while l<r:~while (l<r) {
  p=l~int p=l;~Chọn phần tử cuối làm chốt.
  for j in range(l,r):~for (int j=l;j<r;j++) {
    if a[j]<a[r]:~if (a[j]<a[r]) {~So sánh với chốt.
      a[p],a[j]=a[j],a[p]; p+=1~swap(a[p],a[j]); ++p;
    ~}
  ~}
  a[p],a[r]=a[r],a[p]~swap(a[p],a[r]);~Đặt chốt đúng vị trí.
  if k==p: break~if (k==p) break;
  if k<p: r=p-1~if (k<p) r=p-1;
  else: l=p+1~else l=p+1;
~}
print(a[k])~cout << a[k];~Đọc phần tử thứ k.
""")

add(64,[3,9],[2,0],"Nhập cơ số x (−10…10) và số mũ n (0…12).","Dùng các bit của số mũ để chọn lũy thừa cần nhân. In x mũ n, quy ước số mũ 0 cho kết quả 1.","log(n+1) 1",lambda a:len(a)==2 and abs(a[0])<=10 and 0<=a[1]<=12,"""
x,n=a~long long x=a[0]; int n=a[1];
ans=1~long long ans=1;
while n:~while (n) {
  if n%2: ans*=x~if (n%2) ans*=x;~Nhân khi bit cuối bằng 1.
  x*=x; n//=2~x*=x; n/=2;~Bình phương và dịch số mũ.
~}
print(ans)~cout << ans;~Đọc tích.
""")

for num in [65,68,70]:
    gcdonly=num==70
    intro={65:"Tìm g, x, y thỏa ax + by = g với g là ước chung lớn nhất.",68:"Dùng hệ số Bézout để tìm nghịch đảo của a theo modulo b. In −1 nếu không tồn tại.",70:"Thay cặp số bằng số chia và số dư tới khi dư bằng 0. In ước chung lớn nhất."}[num]
    last={65:"print(u,x,y)~cout << u << ' ' << x << ' ' << y;",68:"print(x%a[1] if u==1 else -1)~cout << (u==1?(x%a[1]+a[1])%a[1]:-1);",70:"print(u)~cout << u;"}[num]
    add(num,[17,43] if num==68 else [84,30],[6,6],"Nhập hai số nguyên dương a b, b ≥ 2.",intro,"log(b) 1",
        lambda a:len(a)==2 and a[0]>0 and a[1]>=2,
        "u,v=a~int u=a[0],v=a[1];\n"+("" if gcdonly else "x,y,s,t=1,0,0,1~int x=1,y=0,s=0,t=1;\n")+"""
while v:~while (v) {
  q=u//v~int q=u/v;~Tính thương nguyên.
  u,v=v,u-q*v~tie(u,v)=make_pair(v,u-q*v);~Thay số chia bằng phần dư.
"""+("" if gcdonly else """
  x,s=s,x-q*s~tie(x,s)=make_pair(s,x-q*s);~Cập nhật hệ số thứ nhất.
  y,t=t,y-q*t~tie(y,t)=make_pair(t,y-q*t);~Cập nhật hệ số thứ hai.
""")+"\n~}\n"+last+"~Đọc kết quả cuối cùng.")

for num in (66,67,72):
    intro={66:"Chia hết cho từng ước nhỏ nhất để in các thừa số nguyên tố có lặp.",67:"Mỗi số mũ cung cấp các cách chọn và một tổng cấp số nhân. In số ước và tổng ước.",72:"Loại phần bội của từng thừa số nguyên tố khác nhau. In số lượng số nguyên dương không vượt n và nguyên tố cùng nhau với n."}[num]
    start={66:"",67:"count=total=1~int count=1,total=1;",72:"phi=n~int phi=n;"}[num]
    prep="    power=s=1; k=0~int power=1,s=1,k=0;" if num==67 else ""
    step={66:"print(d,end=' ')~cout << d << ' ';~In thừa số.",67:"power*=d; s+=power; k+=1~power*=d; s+=power; ++k;~Cộng lũy thừa của ước.",72:""}[num]
    update={66:"",67:"count*=k+1; total*=s~count*=k+1; total*=s;~Kết hợp các lựa chọn.",72:"phi-=phi//d~phi-=phi/d;~Trừ phần bội của ước."}[num]
    end={66:"",67:"print(count,total)~cout << count << ' ' << total;~In số ước và tổng ước.",72:"print(phi)~cout << phi;~Đọc phi."}[num]
    scalar(num,60,2,2,999,intro,"√n 1",f"""
{start}
d=2~int d=2;
while n>1:~while (n>1) {{
  if d*d>n: d=n~if (d*d>n) d=n;~Nếu không còn ước nhỏ thì phần còn lại là nguyên tố.
  if n%d==0:~if (n%d==0) {{
{prep}
    while n%d==0:~while (n%d==0) {{
      {step}
      n//=d~n/=d;~Chia bỏ một thừa số.
    ~}}
    {update}
  ~}}
  d+=1~++d;
~}}
{end}
""")

scalar(69,341,2,0,999,"Kiểm tra dạng n−1 = d·2^s bằng các cơ sở 2, 3, 5, 7. Trong miền này, in 1 nếu nguyên tố, 0 nếu hợp số hoặc nhỏ hơn 2.","log(n+1) 1","""
if n<2 or n%2==0:~if (n<2 || n%2==0) {~Xét riêng số nhỏ và số chẵn.
  print(int(n==2)); return~cout << (n==2); return;
~}
d,s=n-1,0~int d=n-1,s=0;
while d%2==0:~while (d%2==0) {
  d//=2; s+=1~d/=2; ++s;~Tách thừa số 2.
~}
for b in (2,3,5,7):~for (int b:{2,3,5,7}) {
  if b>=n: continue~if (b>=n) continue;
  e,x,t=d,1,b~int e=d,x=1,t=b;
  while e:~while (e) {
    if e%2: x=x*t%n~if (e%2) x=x*t%n;~Tính lũy thừa theo modulo n.
    t=t*t%n; e//=2~t=t*t%n; e/=2;
  ~}
  if x==1 or x==n-1: continue~if (x==1 || x==n-1) continue;
  for j in range(s-1):~for (int j=0;j<s-1;j++) {
    x=x*x%n~x=x*x%n;~Bình phương để tìm phần dư n−1.
    if x==n-1: break~if (x==n-1) break;
  ~}
  if x!=n-1:~if (x!=n-1) {
    print(0); return~cout << 0; return;~Tìm thấy cơ sở chứng minh hợp số.
  ~}
~}
print(1)~cout << 1;~Đã vượt qua mọi cơ sở cần xét.
""")

scalar(71,18,2,2,100,"Mỗi hợp số được đánh dấu đúng một lần bằng ước nguyên tố nhỏ nhất. In các số nguyên tố tới n.","n n","""
lp=[0]*(n+1)~vector<int> lp(n+1);
primes=[]~vector<int> primes;
for i in range(2,n+1):~for (int i=2;i<=n;i++) {
  if not lp[i]:~if (!lp[i]) {~Xét số chưa có ước nguyên tố nhỏ nhất.
    lp[i]=i; primes.append(i)~lp[i]=i; primes.push_back(i);
  ~}
  for p in primes:~for (int p:primes) {
    if p>lp[i] or i*p>n: break~if (p>lp[i] || i*p>n) break;
    lp[i*p]=p~lp[i*p]=p;~Gán ước nhỏ nhất cho tích.
  ~}
~}
print(*primes)~for (int x:primes) cout << x << ' ';~Đọc danh sách nguyên tố.
""")

scalar(73,3,1,1,6,"In mã Gray n bit dưới dạng thập phân. Hai mã liên tiếp chỉ khác nhau đúng một bit.","2ⁿ 1","""
for i in range(1<<n):~for (int i=0;i<(1<<n);++i) {
  g=i^(i>>1)~int g=i^(i>>1);~XOR số hiện tại với chính nó dịch phải một bit.
  print(g,end=' ')~cout << g << ' ';~Đọc mã Gray.
~}
""")

scalar(74,13,0,0,127,"Liệt kê mọi mặt nạ con theo thứ tự giảm dần, kể cả 0. k là số bit 1 của n.","2ᵏ 1","""
s=n~int s=n;
while True:~while (true) {
  print(s,end=' ')~cout << s << ' ';~Xuất tập con hiện tại.
  if s==0: break~if (!s) break;
  s=(s-1)&n~s=(s-1)&n;~Giảm một rồi loại bit không có trong n.
~}
""")

add(119,[10,4,16,5,10,8,20],[1,2,1],"Nhập sức chứa rồi các cặp khối lượng, giá trị. Tất cả từ 1 đến 99.","Ưu tiên giá trị trên một đơn vị khối lượng cao nhất. Cho phép lấy một phần vật. In tử và mẫu tối giản của tổng giá trị.","n·log(n) n",lambda a:len(a)>=3 and len(a)%2==1 and all(1<=x<=99 for x in a),"""
from math import gcd~
cap=a[0]~int cap=a[0];
items=list(zip(a[1::2],a[2::2]))~vector<pair<int,int>> items;
~for (int i=1;i<(int)a.size();i+=2) items.push_back({a[i],a[i+1]});
items.sort(key=lambda p:-p[1]/p[0])~stable_sort(items.begin(),items.end(),[](auto x,auto y){return x.second*y.first>y.second*x.first;});~Xếp giảm dần theo giá trị trên khối lượng.
num,den=0,1~int num=0,den=1;
for w,v in items:~for (auto [w,v]:items) {
  take=min(w,cap)~int take=min(w,cap);~Tính khối lượng còn có thể lấy.
  num=num*w+take*v; den=w~num=num*w+take*v; den=w;
  if take==w: num//=w; den=1~if (take==w) {num/=w; den=1;}
  cap-=take~cap-=take;
  if cap==0: break~if (!cap) break;~Dừng khi túi đầy.
~}
g=gcd(num,den)~int g=gcd(num,den);
print(num//g,den//g)~cout << num/g << ' ' << den/g;~Rút gọn kết quả.
""")

scalar(120,11,2,2,48,"Chia n thành ít nhất hai số nguyên dương. Tách các thừa số 3 và giữ phần dư 2, 3 hoặc 4 để tích lớn nhất.","n 1","""
if n<=3:~if (n<=3) {~Kiểm tra trường hợp phải tách ít nhất hai phần.
  print(n-1); return~cout << n-1; return;
~}
ans=1~int ans=1;
while n>4:~while (n>4) {
  n-=3; ans*=3~n-=3; ans*=3;~Tách một thừa số 3.
~}
print(ans*n)~cout << ans*n;~Nhân phần còn lại.
""")

points = """
p=list(zip(a[::2],a[1::2]))~vector<pair<int,int>> p;
~for (int i=0;i<(int)a.size();i+=2) p.push_back({a[i],a[i+1]});
n=len(p)~int n=p.size();
"""
cross = """
def cross(u,v,w):~auto cross=[](auto u,auto v,auto w) {
  return (v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0])~return (v.first-u.first)*(w.second-u.second)-(v.second-u.second)*(w.first-u.first);
~};
"""
add(121,[1,1,7,5,2,6,6,1],[0,0,1,1,2,2,3,3],"Nhập x y của bốn điểm A B C D.","Kiểm tra hai hình bao và hướng quay. In 1 nếu đoạn AB và CD có điểm chung, 0 nếu không.","1 1",lambda a:len(a)==8,points+cross+"""
u,v,w,z=p~auto u=p[0],v=p[1],w=p[2],z=p[3];
for i in range(2):~for (int i=0;i<2;i++) {
  lo=max(min(u[i],v[i]),min(w[i],z[i]))~int lo=max(min(a[i],a[i+2]),min(a[i+4],a[i+6]));~Chiếu hai đoạn lên từng trục.
  hi=min(max(u[i],v[i]),max(w[i],z[i]))~int hi=min(max(a[i],a[i+2]),max(a[i+4],a[i+6]));
  if lo>hi:~if (lo>hi) {
    print(0); return~cout << 0; return;~Hai hình bao rời nhau.
  ~}
~}
s=cross(u,v,w)*cross(u,v,z)~long long s=1LL*cross(u,v,w)*cross(u,v,z);~Xét hai phía của đường thẳng AB.
t=cross(w,z,u)*cross(w,z,v)~long long t=1LL*cross(w,z,u)*cross(w,z,v);~Xét hai phía của đường thẳng CD.
print(int(s<=0 and t<=0))~cout << (s<=0 && t<=0);~Kết hợp hai điều kiện.
""")
add(122,[0,2,6,7,3,3,1,5,4,4],[1,1,1,1],"Nhập từ 2 đến 12 cặp x y.","Duyệt từng cặp điểm và giữ bình phương khoảng cách nhỏ nhất. Dùng bình phương để so sánh chính xác trên lưới nguyên.","n² n",lambda a:len(a)>=4 and len(a)%2==0,points+"""
best=10**9~int best=1000000000;
for i in range(n):~for (int i=0;i<n;i++) {
  for j in range(i):~for (int j=0;j<i;j++) {
    dx,dy=p[i][0]-p[j][0],p[i][1]-p[j][1]~int dx=p[i].first-p[j].first, dy=p[i].second-p[j].second;~Xét cặp điểm i và j.
    best=min(best,dx*dx+dy*dy)~best=min(best,dx*dx+dy*dy);~Cập nhật khoảng cách bình phương.
  ~}
~}
print(best)~cout << best;~In giá trị nhỏ nhất.
""")


def polygon(a):
    if len(a)<6 or len(a)%2:
        return False
    pts=list(zip(a[::2],a[1::2]))
    if len(set(pts))!=len(pts):
        return False
    # Strictly convex, no collinear vertices or self intersections.
    return any(all(sign*((v[0]-u[0])*(w[1]-u[1])-(v[1]-u[1])*(w[0]-u[0]))>0
                   for u,v in zip(pts,pts[1:]+pts[:1]) for w in pts if w not in (u,v))
               for sign in (-1,1))


for i in [123,124]:
    pick=i==123
    add(i,[1,1,5,1,6,3,4,6,1,4],[0,0,1,0,0,1],"Nhập x y của 3–12 đỉnh đa giác lồi nghiêm ngặt, theo thứ tự quanh biên.",
        "Định lý Pick liên hệ diện tích, số điểm nguyên trên biên và bên trong. In số điểm trong, số điểm biên và hai lần diện tích." if pick else
        "Cộng các tích chéo theo cạnh có hướng. In hai lần diện tích để giữ kết quả nguyên.",
        "n·log(C) n" if pick else "n n",polygon,points+("""
from math import gcd~
b=0~int b=0;
""" if pick else "")+"""
area=0~int area=0;
for i in range(n):~for (int i=0;i<n;i++) {
  j=(i+1)%n~int j=(i+1)%n;
  x,y=p[i]; u,v=p[j]~auto [x,y]=p[i]; auto [u,v]=p[j];
  area+=x*v-y*u~area+=x*v-y*u;~Cộng tích chéo của cạnh hiện tại.
"""+("  b+=gcd(abs(x-u),abs(y-v))~b+=gcd(abs(x-u),abs(y-v));~Đếm các điểm nguyên mới trên cạnh.\n" if pick else "")+"""
~}
area=abs(area)~area=abs(area);
"""+("""inside=(area-b+2)//2~int inside=(area-b+2)/2;~Suy ra số điểm nguyên bên trong.
print(inside,b,area)~cout << inside << ' ' << b << ' ' << area;~Đọc kết quả theo định lý Pick.
""" if pick else "print(area)~cout << area;~Đọc hai lần diện tích."))

add(125,[0,0,1,3,2,2,3,4,5,0,4,1],[0,0,1,1],"Nhập 2–12 cặp x y phân biệt.","Andrew dựng nửa dưới và nửa trên theo thứ tự từ điển. In các đỉnh bao lồi, bỏ điểm thẳng hàng ở giữa.","n·log(n) n",lambda a:len(a)>=4 and 2*len(set(zip(a[::2],a[1::2])))==len(a),points+cross+"""
p.sort()~sort(p.begin(),p.end());~Sắp theo hoành độ rồi tung độ.
hull=[]~vector<pair<int,int>> hull;
for turn in range(2):~for (int turn=0;turn<2;turn++) {
  row=[]~vector<pair<int,int>> row;
  for w in p:~for (auto w:p) {
    while len(row)>1 and cross(row[-2],row[-1],w)<=0:~while (row.size()>1 && cross(row[row.size()-2],row.back(),w)<=0) {
      row.pop()~row.pop_back();~Loại đỉnh tạo khúc rẽ không trái.
    ~}
    row.append(w)~row.push_back(w);~Thêm đỉnh mới.
  ~}
  hull.extend(row[:-1])~hull.insert(hull.end(),row.begin(),row.end()-1);~Ghép một nửa bao lồi.
  p.reverse()~reverse(p.begin(),p.end());
~}
for x,y in hull:~for (auto [x,y]:hull) {
  print(x,y,end=' ')~cout << x << ' ' << y << ' ';~In tọa độ đỉnh.
~}
""")
add(126,[3,4,5],[1,1],"Nhập số viên ở mỗi đống, từ 0 đến 999.","Trong Nim thường, giá trị Grundy của một đống bằng kích thước của nó. In tổng XOR và 1 nếu người đi trước có chiến lược thắng, 0 nếu thua.","n 1",lambda a:min(a)>=0,"""
g=0~int g=0;
for x in a:~for (int x:a) {
  g^=x~g^=x;~Ghép giá trị Grundy của đống hiện tại bằng XOR.
~}
print(g,int(g!=0))~cout << g << ' ' << (g!=0);~XOR bằng 0 là thế thua.
""")
