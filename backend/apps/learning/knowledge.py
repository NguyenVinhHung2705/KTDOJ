from pathlib import PurePath

from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import path
from io import BytesIO

from common.api import endpoint, fail, text
from .document_preview import text_preview
from .models import KnowledgePost

MAX_FILE = 8 * 1024 * 1024
EXTENSIONS = {'.pdf', '.txt', '.md', '.docx', '.xlsx', '.pptx', '.zip'}


def can_share(user):
    return user.is_authenticated and user.is_active and (user.is_superuser or user.groups.filter(name__iexact='teacher').exists())


def info(post, user, allowed):
    return {'id': post.pk, 'title': post.title, 'content': post.content,
            'author': post.author.username, 'created': post.created.isoformat(),
            'filename': post.filename, 'can_delete': allowed and (user.is_superuser or post.author_id == user.pk)}


@endpoint(['GET', 'POST'], public=True)
def posts(request):
    allowed = can_share(request.user)
    if request.method == 'GET':
        query = request.query_params.get('q', '')[:200]
        rows = KnowledgePost.objects.select_related('author').defer('attachment').order_by('-created')
        if query:
            from django.db.models import Q
            rows = rows.filter(Q(title__icontains=query) | Q(content__icontains=query))
        return {'can_share': allowed, 'posts': [info(p, request.user, allowed) for p in rows[:100]]}
    if not allowed:
        fail('Chỉ admin và teacher được chia sẻ kiến thức.', 403)
    title = text(request.data, 'title', 200)
    content = text(request.data, 'content', 30000, required=False)
    upload = request.FILES.get('file')
    filename, data = '', b''
    if upload:
        filename = PurePath(upload.name.replace('\\', '/')).name
        if len(filename) > 200 or PurePath(filename).suffix.lower() not in EXTENSIONS:
            fail('Hỗ trợ PDF, TXT, MD, DOCX, XLSX, PPTX và ZIP.')
        if upload.size > MAX_FILE:
            fail('Tệp tối đa 8 MB.')
        data = upload.read(MAX_FILE + 1)
        if not data or len(data) > MAX_FILE:
            fail('Tệp rỗng hoặc vượt quá 8 MB.')
    if not content and not data:
        fail('Hãy viết nội dung hoặc đính kèm tài liệu.')
    post = KnowledgePost.objects.create(author=request.user, title=title, content=content, filename=filename, attachment=data)
    return info(post, request.user, allowed)


@endpoint(public=True)
def download(request, pk, preview=False):
    post = get_object_or_404(KnowledgePost, pk=pk)
    if not post.filename:
        fail('Bài chia sẻ không có tệp đính kèm.', 404)
    data = bytes(post.attachment)
    if not preview:
        response = FileResponse(BytesIO(data), as_attachment=True, filename=post.filename,
                                content_type='application/octet-stream')
    elif PurePath(post.filename).suffix.lower() == '.pdf':
        if not data.startswith(b'%PDF-'):
            fail('Không thể đọc tệp PDF này.')
        response = FileResponse(BytesIO(data), filename=post.filename, content_type='application/pdf')
    else:
        try:
            content = text_preview(post.filename, data)
        except ValueError:
            fail('Không thể xem trước tệp này. Bạn có thể tải bản gốc.')
        response = HttpResponse(content, content_type='text/plain; charset=utf-8')
        response['Content-Disposition'] = 'inline'
    response['X-Content-Type-Options'] = 'nosniff'
    response['Content-Security-Policy'] = "sandbox"
    return response


@endpoint(['POST'])
def remove(request, pk):
    post = get_object_or_404(KnowledgePost, pk=pk)
    if not info(post, request.user, can_share(request.user))['can_delete']:
        fail('Bạn không có quyền xóa bài chia sẻ này.', 403)
    post.delete()
    return {'deleted': True}


urlpatterns = [
    path('knowledge/', posts),
    path('knowledge/<int:pk>/file/', download),
    path('knowledge/<int:pk>/preview/', download, {'preview': True}),
    path('knowledge/<int:pk>/delete/', remove),
]
