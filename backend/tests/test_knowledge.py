from io import BytesIO
from zipfile import ZipFile

from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext

from apps.learning.models import KnowledgePost


class KnowledgeTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user('teacher1')
        self.teacher.groups.add(Group.objects.get(name='teacher'))
        self.student = User.objects.create_user('student1')
        self.staff = User.objects.create_user('staff1', is_staff=True)
        self.admin = User.objects.create_superuser('admin1', password='test')

    def test_post_permissions_and_download(self):
        for user in (None, self.student, self.staff):
            self.client.logout()
            if user:
                self.client.force_login(user)
            self.assertEqual(self.client.post('/api/knowledge/', {'title':'Denied', 'content':'x'}).status_code, 403)
        self.assertFalse(KnowledgePost.objects.exists())
        self.client.force_login(self.teacher)
        result = self.client.post('/api/knowledge/', {'title':'PDF lesson', 'content':'Read this',
            'file':SimpleUploadedFile('lesson.pdf', b'%PDF-1.4 example')})
        self.assertEqual(result.status_code, 200, result.content)
        pk = result.json()['id']
        self.client.logout()
        self.assertEqual(len(self.client.get('/api/knowledge/').json()['posts']), 1)
        response = self.client.get(f'/api/knowledge/{pk}/file/')
        self.assertEqual(b''.join(response.streaming_content), b'%PDF-1.4 example')
        self.assertIn('attachment;', response['Content-Disposition'])
        preview = self.client.get(f'/api/knowledge/{pk}/preview/')
        self.assertEqual(preview["Content-Type"], "application/pdf")
        self.assertIn('inline;', preview['Content-Disposition'])
        self.assertEqual(preview["X-Content-Type-Options"], "nosniff")
        self.assertEqual(b''.join(preview.streaming_content), b'%PDF-1.4 example')
        self.client.force_login(self.student)
        self.assertEqual(self.client.post(f'/api/knowledge/{pk}/delete/', {}).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(f'/api/knowledge/{pk}/delete/', {}).status_code, 200)

    def test_preview_documents_as_inert_text_and_download_original(self):
        def packaged(files):
            data = BytesIO()
            with ZipFile(data, "w") as archive:
                for path, text in files.items():
                    archive.writestr(path, text)
            return data.getvalue()

        cases = [
            ("md", b"# Test <script>test()</script>", "# Test <script>test()</script>"),
            ("TXT", "Đồ thị".encode("utf-8-sig"), "Đồ thị"),
            ("zip", packaged({"example.txt": "secret content"}), "example.txt"),
            ("docx", packaged({"word/document.xml": '<doc xmlns="test"><p><r><t>Xin </t><t>chào</t></r></p></doc>'}), "Xin chào"),
            ("pptx", packaged({"ppt/slides/slide1.xml": "<slide><p><t>Intro</t></p></slide>"}), "Trang chiếu 1\nIntro"),
            ("xlsx", packaged({"xl/sharedStrings.xml": "<sst><si><t>Total</t></si></sst>",
                               "xl/worksheets/sheet1.xml": '<sheet><row><c t="s"><v>0</v></c><c><v>5</v></c></row></sheet>'}),
             "Trang tính 1\nTotal\t5"),
        ]
        for ext, data, expected in cases:
            with self.subTest(ext=ext):
                post = KnowledgePost.objects.create(author=self.teacher, title="Test", filename="a."+ext, attachment=data)
                url = f"/api/knowledge/{post.pk}/"
                response = self.client.get(url+"preview/")
                self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
                self.assertEqual(response.content.decode(), expected)
                self.assertEqual(response["Content-Security-Policy"], "sandbox")
                self.assertEqual(b"".join(self.client.get(url+"file/").streaming_content), data)

    def test_preview_rejects_invalid_documents_and_missing_file(self):
        data = BytesIO()
        with ZipFile(data, "w") as archive:
            archive.writestr("word/document.xml", '<!DOCTYPE doc [<!ENTITY secret "bad">]><doc/>')
        for name, body in [("wrong.pdf", b"<html>"), ("bad.docx", data.getvalue()), ("bad.zip", b"invalid")]:
            post = KnowledgePost.objects.create(author=self.teacher, title="Bad", filename=name, attachment=body)
            self.assertEqual(self.client.get(f"/api/knowledge/{post.pk}/preview/").status_code, 400)
        empty = KnowledgePost.objects.create(author=self.teacher, title="Text", content="Text only")
        self.assertEqual(self.client.get(f"/api/knowledge/{empty.pk}/preview/").status_code, 404)

    def test_teacher_list_checks_group_once(self):
        KnowledgePost.objects.bulk_create([
            KnowledgePost(author=author, title=str(n), content="Demo")
            for n, author in enumerate([self.teacher, self.admin] * 5)
        ])
        self.client.force_login(self.teacher)
        with CaptureQueriesContext(connection) as queries:
            data = self.client.get("/api/knowledge/").json()
        self.assertEqual(len(data["posts"]), 10)
        for post in data["posts"]:
            self.assertEqual(post["can_delete"], post["author"] == self.teacher.username)
        self.assertEqual(sum('FROM "auth_group"' in q["sql"] for q in queries), 1)

    def test_validation_and_teacher_ownership(self):
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.post('/api/knowledge/', {'title':'Empty'}).status_code, 400)
        self.assertEqual(self.client.post('/api/knowledge/', {'title':'Unsafe',
            'file':SimpleUploadedFile('page.html', b'<html>')} ).status_code, 400)
        post = KnowledgePost.objects.create(author=self.admin, title='Admin post', content='Hello')
        self.assertEqual(self.client.post(f'/api/knowledge/{post.pk}/delete/', {}).status_code, 403)
        self.assertEqual(self.client.get('/api/knowledge/?q=missing').json()['posts'], [])
