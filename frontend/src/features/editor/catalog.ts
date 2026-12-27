import { snippetCompletion, type Completion } from '@codemirror/autocomplete'

function names(type:string, values:string):Completion[] {
  return values.split(/\s+/).map(label=>({label,type}))
}

function template(label:string, text:string, info:string, detail='Mẫu code'):Completion {
  return snippetCompletion(text,{label, type:'snippet', info, detail, boost:4})
}

// Keep signatures as documentation. Only insert parentheses and a cursor stop.
function functions(...entries:[string,string][]):Completion[] {
  return entries.map(([signature,info])=>{
    const label=signature.split('(')[0]
    const detail=signature.slice(label.length)
    return snippetCompletion(label+(detail==='()'?'()':'(#{0})'),{label,type:'function',detail,info})
  })
}

const size=functions(['size()','Số phần tử hiện có.'],['empty()','Kiểm tra xem có rỗng hay không.'])
const collection=[
  ...size, ...functions(['begin()','Iterator đến phần tử đầu tiên.'],['end()','Iterator ngay sau phần tử cuối.'],
    ['clear()','Xóa tất cả phần tử.'],['erase(pos)','Xóa phần tử ở vị trí chỉ định.'],
    ['insert(pos, value)','Chèn phần tử vào vị trí chỉ định.']),
]
const sequence=[
  ...collection, ...functions(['push_back(value)','Thêm phần tử vào cuối.'],['pop_back()','Bỏ phần tử cuối.'],
    ['front()','Truy cập phần tử đầu.'],['back()','Truy cập phần tử cuối.'],
    ['resize(n)','Đổi số phần tử thành n.'],['at(i)','Truy cập phần tử thứ i có kiểm tra giới hạn.']),
]
const ordered=[
  ...size,...functions(['begin()','Iterator đến phần tử đầu.'],['end()','Iterator ngay sau phần tử cuối.'],
    ['insert(value)','Chèn phần tử.'],['erase(key)','Xóa phần tử theo khóa.'],['clear()','Xóa tất cả phần tử.'],
    ['find(key)','Tìm phần tử theo khóa.'],['count(key)','Đếm số phần tử có khóa tương ứng.']),
]
const bounds=functions(['lower_bound(key)','Vị trí đầu tiên có khóa không nhỏ hơn key.'],
  ['upper_bound(key)','Vị trí đầu tiên có khóa lớn hơn key.'])
const stack=[...size,...functions(['push(value)','Thêm phần tử.'],['pop()','Bỏ phần tử trên cùng.'],['top()','Xem phần tử trên cùng.'])]
const queue=[...size,...functions(['push(value)','Thêm vào cuối hàng đợi.'],['pop()','Bỏ phần tử đầu.'],
  ['front()','Xem đầu hàng đợi.'],['back()','Xem cuối hàng đợi.'])]

export const cppMembers:Record<string,Completion[]>={
  vector:[...sequence,...functions(['emplace_back(args...)','Tạo phần tử mới ở cuối vector.'],
    ['reserve(n)','Dự trữ bộ nhớ cho ít nhất n phần tử.'],['capacity()','Trả về dung lượng hiện tại.'])],
  string:[...sequence,...functions(['length()','Độ dài chuỗi.'],['find(str)','Tìm vị trí chuỗi con.'],
    ['substr(pos, count)','Lấy chuỗi con từ pos.'],['append(str)','Nối chuỗi vào cuối.'],['c_str()','Truy cập chuỗi dạng C.'])],
  deque:[...sequence,...functions(['push_front(value)','Thêm vào đầu.'],['pop_front()','Bỏ phần tử đầu.'])],
  map:[...ordered,...bounds], multimap:[...ordered,...bounds], set:[...ordered,...bounds], multiset:[...ordered,...bounds],
  unordered_map:ordered, unordered_set:ordered, stack, queue, priority_queue:stack,
  pair:names('property','first second'),
  cin:functions(['tie(stream)','Đặt luồng liên kết.'],['get()','Đọc một ký tự.'],['ignore(n)','Bỏ qua n ký tự.']),
  cout:functions(['precision(n)','Đặt độ chính xác khi in số thực.'],['flush()','Đẩy dữ liệu ra luồng.']),
}

export const std:Completion[]=[
  ...names('type','vector string pair tuple map set multiset multimap unordered_map unordered_set queue priority_queue stack deque array bitset size_t'),
  ...names('variable','cin cout cerr endl fixed ios'),
  template('vector<int>', 'vector<int> #{1:a}(#{2:n});#{0}', 'Khai báo vector số nguyên gồm n phần tử.'),
  ...functions(
    ['sort(first, last)','Sắp xếp đoạn [first, last). Thư viện <algorithm>.'],
    ['stable_sort(first, last)','Sắp xếp ổn định. Thư viện <algorithm>.'],
    ['min(a, b)','Giá trị nhỏ hơn.'],['max(a, b)','Giá trị lớn hơn.'],['swap(a, b)','Đổi chỗ hai giá trị.'],
    ['reverse(first, last)','Đảo ngược thứ tự các phần tử.'],['find(first, last, x)','Tìm phần tử x.'],
    ['lower_bound(first, last, x)','Tìm vị trí đầu tiên ≥ x trong đoạn đã sắp xếp.'],
    ['upper_bound(first, last, x)','Tìm vị trí đầu tiên > x trong đoạn đã sắp xếp.'],
    ['binary_search(first, last, x)','Kiểm tra x có trong đoạn đã sắp xếp.'],
    ['min_element(first, last)','Tìm vị trí phần tử nhỏ nhất.'],['max_element(first, last)','Tìm vị trí phần tử lớn nhất.'],
    ['unique(first, last)','Gộp các phần tử trùng nhau liên tiếp.'],['fill(first, last, x)','Gán x cho mọi phần tử của đoạn.'],
    ['accumulate(first, last, init)','Tính tổng với giá trị đầu init. Thư viện <numeric>.'],
    ['iota(first, last, x)','Gán dãy số tăng dần bắt đầu từ x. Thư viện <numeric>.'],
    ['gcd(a, b)','Ước chung lớn nhất. Thư viện <numeric>.'],['lcm(a, b)','Bội chung nhỏ nhất. Thư viện <numeric>.'],
    ['sqrt(x)','Căn bậc hai.'],['abs(x)','Giá trị tuyệt đối.'],['pow(x, y)','Tính x mũ y.'],
    ['make_pair(a, b)','Tạo một cặp giá trị.'],['getline(stream, s)','Đọc một dòng vào chuỗi s.'],
    ['to_string(x)','Đổi số thành chuỗi.'],['stoi(s)','Đổi chuỗi thành số nguyên.'],['setprecision(n)','Đặt độ chính xác khi in.']),
]

export const cppOptions:Completion[]=[
  ...std, ...names('keyword','alignas auto break case catch const constexpr continue default delete do enum false inline namespace new nullptr operator private public return sizeof static struct switch template this throw true try typedef typename using virtual void'),
  ...names('type','bool char double float int long short signed unsigned'), {label:'std',type:'namespace'},
  template('for','for (int #{1:i} = 0; #{1:i} < #{2:n}; #{1:i}++) {\n\t#{0}\n}', 'Vòng lặp theo chỉ số từ 0 đến n − 1.'),
  template('for range','for (auto #{1:x} : #{2:a}) {\n\t#{0}\n}', 'Duyệt từng phần tử trong dãy.'),
  template('if','if (#{1}) {\n\t#{0}\n}', 'Rẽ nhánh theo điều kiện.'),
  template('else','else {\n\t#{0}\n}', 'Nhánh còn lại của if.'),
  template('while','while (#{1}) {\n\t#{0}\n}', 'Lặp khi điều kiện còn đúng.'),
  template('class','class #{1:Name} {\npublic:\n\t#{0}\n};', 'Khai báo lớp.'),
  template('main','int main() {\n\t#{0}\n\treturn 0;\n}', 'Hàm chính của chương trình C++.'),
  template('fastio','std::ios::sync_with_stdio(false);\nstd::cin.tie(nullptr);#{0}', 'Tăng tốc nhập xuất bằng cin và cout.'),
  template('readarr','std::vector<int> #{1:a}(#{2:n});\nfor (auto &x : #{1:a}) std::cin >> x;#{0}', 'Đọc n số nguyên vào vector.'),
  template('readints','int #{1:a}, #{2:b};\nstd::cin >> #{1:a} >> #{2:b};#{0}', 'Nhập hai số nguyên.'),
]

const pyList=functions(['append(x)','Thêm x vào cuối danh sách.'],['extend(iterable)','Nối thêm các phần tử.'],
  ['insert(i, x)','Chèn x vào vị trí i.'],['pop(i=-1)','Xóa và trả về phần tử đã chọn.'],
  ['remove(x)','Xóa lần xuất hiện đầu tiên của x.'],['sort()','Sắp xếp trực tiếp danh sách.'],
  ['reverse()','Đảo ngược thứ tự danh sách.'],['index(x)','Vị trí đầu tiên của x.'],
  ['count(x)','Đếm số lần xuất hiện của x.'],['clear()','Xóa tất cả phần tử.'],['copy()','Sao chép danh sách.'])

export const pyMembers:Record<string,Completion[]>={
  list:pyList,
  dict:functions(['get(key, default)','Lấy giá trị hoặc giá trị mặc định.'],['items()','Duyệt các cặp khóa và giá trị.'],
    ['keys()','Duyệt các khóa.'],['values()','Duyệt các giá trị.'],['pop(key)','Xóa và trả về giá trị.'],['update(other)','Cập nhật từ điển.']),
  set:functions(['add(x)','Thêm phần tử x.'],['discard(x)','Bỏ x nếu có.'],['remove(x)','Xóa phần tử x.'],
    ['union(other)','Hợp hai tập hợp.'],['intersection(other)','Giao hai tập hợp.']),
  str:functions(['split(sep)','Tách chuỗi thành danh sách.'],['join(iterable)','Nối các chuỗi.'],['strip()','Bỏ khoảng trắng ở hai đầu.'],
    ['replace(old, new)','Thay thế chuỗi con.'],['find(sub)','Tìm vị trí chuỗi con.'],['lower()','Chuyển thành chữ thường.'],
    ['upper()','Chuyển thành chữ hoa.'],['isdigit()','Kiểm tra chuỗi chỉ gồm chữ số.']),
  math:[...names('constant','pi e inf'),...functions(['sqrt(x)','Căn bậc hai.'],['isqrt(n)','Phần nguyên căn bậc hai của n.'],
    ['gcd(a, b)','Ước chung lớn nhất.'],['lcm(a, b)','Bội chung nhỏ nhất.'],['floor(x)','Làm tròn xuống.'],
    ['ceil(x)','Làm tròn lên.'],['factorial(n)','Tính n giai thừa.'],['comb(n, k)','Số tổ hợp chập k của n.'])],
  sys:[...names('property','stdin stdout stderr maxsize'),...functions(['setrecursionlimit(n)','Đặt giới hạn độ sâu đệ quy.'],['exit()','Thoát chương trình.'])],
  heapq:functions(['heappush(heap, x)','Thêm x vào heap.'],['heappop(heap)','Lấy phần tử nhỏ nhất.'],['heapify(a)','Tạo heap từ danh sách.']),
  bisect:functions(['bisect_left(a, x)','Vị trí chèn bên trái của x.'],['bisect_right(a, x)','Vị trí chèn bên phải của x.']),
  collections:functions(['Counter(data)','Đếm tần suất.'],['deque(iterable)','Hàng đợi hai đầu.'],['defaultdict(factory)','Từ điển với giá trị mặc định.']),
}

export const pyOptions:Completion[]=[
  ...names('keyword','and as assert async await break continue del elif except False finally from global in is lambda None nonlocal not or pass raise return True with yield'),
  ...functions(['print(*values, sep, end)','In các giá trị ra màn hình.'],['input()','Đọc một dòng dữ liệu.'],
    ['range(start, stop, step)','Tạo dãy số nguyên, không bao gồm stop.'],['len(obj)','Số phần tử.'],
    ['map(func, iterable)','Áp dụng hàm cho từng phần tử.'],['sum(iterable)','Tổng các phần tử.'],
    ['sorted(iterable)','Trả về danh sách đã sắp xếp.'],['enumerate(iterable)','Duyệt cả chỉ số và giá trị.'],
    ['min(iterable)','Giá trị nhỏ nhất.'],['max(iterable)','Giá trị lớn nhất.'],['abs(x)','Giá trị tuyệt đối.'],
    ['zip(*iterables)','Ghép các phần tử có cùng chỉ số.'],['int(x)','Chuyển sang số nguyên.'],
    ['list(iterable)','Tạo danh sách.'],['str(x)','Chuyển thành chuỗi.']),
  template('for','for #{1:i} in range(#{2:n}):\n\t#{0}', 'Vòng lặp theo chỉ số từ 0 đến n − 1.'),
  template('for in','for #{1:x} in #{2:a}:\n\t#{0}', 'Duyệt từng phần tử.'),
  template('if','if #{1}:\n\t#{0}', 'Rẽ nhánh theo điều kiện.'),
  template('else','else:\n\t#{0}', 'Nhánh còn lại của if.'),
  template('while','while #{1}:\n\t#{0}', 'Lặp khi điều kiện còn đúng.'),
  template('def','def #{1:solve}(#{2}):\n\t#{0}', 'Khai báo hàm.'),
  template('class','class #{1:Name}:\n\t#{0}', 'Khai báo lớp.'),
  template('main','def main():\n\t#{1:pass}\n\nif __name__ == "__main__":\n\tmain()#{0}', 'Tạo hàm main và gọi khi chạy trực tiếp.'),
  template('readarr','#{1:a} = list(map(int, input().split()))#{0}', 'Đọc một dãy số nguyên.'),
  template('readints','#{1:a}, #{2:b} = map(int, input().split())#{0}', 'Nhập hai số nguyên.'),
]
