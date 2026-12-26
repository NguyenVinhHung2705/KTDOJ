from .catalog import catalog, by_topic
from .models import Curriculum


def seed_learning():
    if Curriculum.objects.exists():
        return
    topics, problems = catalog()
    groups = by_topic(problems)
    lessons = {
        "Nhập môn":"Đọc từng biến, xác định đơn vị và thử ở hai biên. Với −8 và 5, tổng là −3. Hãy so sánh dấu và miền giá trị trước khi chọn kiểu số.",
        "Số học":"Để tìm ước chung lớn nhất, thay (a,b) bằng (b,a mod b) đến khi b bằng 0. Ví dụ (18,12) → (12,6) → (6,0).",
        "Mảng":"Nếu S[i] lưu tổng i phần tử đầu thì tổng đoạn [l,r] bằng S[r] − S[l−1]. Đặt S[0] = 0 để xử lý đoạn bắt đầu tại 1.",
        "Xâu ký tự":"Đặt con trỏ ở đầu một đoạn ký tự giống nhau. Khi ký tự thay đổi, xuất ký tự và độ dài đoạn. Đừng bỏ quên đoạn cuối.",
        "Sắp xếp và tìm kiếm":"Sắp tăng dãy rồi chia đôi miền tìm kiếm. Với khoảng [l,r), giữ phần tử đầu tiên không nhỏ hơn x ở nửa còn khả năng chứa đáp án.",
        "Tham lam":"Thử đổi hai quyết định kề nhau. Nếu đổi một nghịch thế luôn cải thiện hoặc giữ nguyên chi phí, có thể lặp thao tác tới khi đạt thứ tự mong muốn.",
        "Cấu trúc dữ liệu":"Ngăn xếp xử lý phần tử vào sau trước. Giữ dãy chỉ số có giá trị tăng dần để tìm phần tử nhỏ hơn gần nhất trong thời gian tuyến tính.",
        "Quy hoạch động":"Định nghĩa trạng thái bằng kết quả của một tiền tố. Xác định trường hợp cơ sở và đảm bảo mỗi chuyển trạng thái chỉ đọc các trạng thái đã tính.",
        "Đồ thị":"Duyệt theo chiều rộng bằng hàng đợi. Đánh dấu đỉnh khi đưa vào hàng để mỗi đỉnh chỉ được thăm một lần. Với đồ thị không trọng số, số lớp là số cạnh tối thiểu.",
    }
    units = [dict(topic=i, requires=t.prerequisite_id, lesson=lessons[t.name], minimum=2, target=2,
                  test=groups[i][0].pk if t.name in ("Nhập môn","Mảng","Xâu ký tự") else None)
             for i,t in topics.items() if t.name in lessons and len(groups.get(i,[]))>=2]
    if units:
        Curriculum.objects.create(version="ktdoj-pilot-1",units=units,published=True)
