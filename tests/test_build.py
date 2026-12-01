import io
import json
import sys
import tempfile
import unittest
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build


class BlogBuildTests(unittest.TestCase):
    def test_build_publishes_article_pages_and_excludes_drafts(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            posts_directory = temporary_path / "posts"
            output_directory = temporary_path / "site"
            posts_directory.mkdir()
            (posts_directory / "public-post.md").write_text(
                '---\ntitle: "Tulisan publik"\ndate: 2026-01-02\n'
                'category: "Filsafat"\nexcerpt: "Ringkasan publik."\npublished: true\n'
                '---\n\nIsi tulisan publik.',
                encoding="utf-8",
            )
            (posts_directory / "draft-post.md").write_text(
                '---\ntitle: "Tulisan draf"\ndate: 2026-01-03\n'
                'category: "Filsafat"\nexcerpt: "Ringkasan draf."\npublished: false\n'
                '---\n\nIsi tulisan draf.',
                encoding="utf-8",
            )

            with patch.object(build, "POSTS_DIR", posts_directory), patch.object(
                build, "OUTPUT", output_directory
            ), patch.object(build, "fetch_firestore_posts", return_value=[]), patch.object(
                build.shutil, "copytree"
            ):
                build.build()

            home = (output_directory / "index.html").read_text(encoding="utf-8")
            self.assertIn("G-9XYG7QZPFV", home)
            self.assertIn("https://www.googletagmanager.com/gtag/js?id=G-9XYG7QZPFV", home)
            self.assertIn('id="btc-live"', home)
            self.assertIn('id="btc-chart-line"', home)
            self.assertIn('id="btc-chart-point"', home)
            self.assertIn("CoinPaprika", home)
            self.assertNotIn("Mission Control", home)
            self.assertNotIn("Rp200.000", home)
            self.assertNotIn("Pelunasan utang", home)
            self.assertNotIn("06:30–10:00", home)
            self.assertIn("Gagasan layak", home)
            self.assertIn('href="/#tulisan">Tulisan</a>', home)
            self.assertIn('href="/#news-feed">Berita</a>', home)
            self.assertIn('href="/shop/">Shop</a>', home)
            self.assertIn('href="/#buku-tamu">Buku tamu</a>', home)
            self.assertIn('href="/#topik">Topik</a>', home)
            self.assertNotIn("news-ojol", home)
            self.assertNotIn("OJOL", home)
            self.assertNotIn("cashflow", home.lower())
            for category in ("bitcoin", "keuangan", "teknologi"):
                self.assertIn(f'id="news-grid-{category}"', home)
                self.assertIn(f'id="news-status-{category}"', home)
            self.assertIn('id="news-refresh"', home)
            self.assertIn('id="news-last-updated"', home)
            self.assertIn("Cointelegraph", home)
            self.assertNotIn("bauval.org", home)
            self.assertIn("Tulisan publik", home)
            self.assertNotIn("Tulisan draf", home)
            self.assertIn("Baca tulisan", home)
            self.assertIn('href="/posts/public-post/"', home)
            self.assertNotIn('href="/?post=public-post"', home)
            self.assertIn("Login admin", home)
            self.assertIn('aria-label="Garanggati, halaman utama"', home)
            self.assertIn('<span class="brand-mark" aria-hidden="true">✳</span>', home)
            self.assertIn("<span>Garanggati</span>", home)
            self.assertIn('<a class="footer-brand" href="/">Garanggati</a>', home)
            self.assertIn('id="buku-tamu"', home)
            self.assertIn('id="donasi-web3"', home)
            self.assertIn("Base Mainnet", home)
            self.assertIn('id="web3-connect"', home)
            self.assertIn('id="web3-recipient-display"', home)
            self.assertIn("USDC sungguhan", home)
            self.assertIn('id="guestbook-form"', home)
            self.assertIn('id="guestbook-name"', home)
            self.assertIn('id="guestbook-message"', home)
            self.assertIn('id="guestbook-list"', home)
            self.assertNotIn("Catatan baru", home)
            for social_url in (
                "https://x.com/husnulirdoq",
                "https://www.facebook.com/husnulirdoq",
                "https://www.instagram.com/husnulirdoq/",
                "https://www.reddit.com/user/husnulirdoq/",
                "https://wa.me/628175404449",
                "https://www.youtube.com/@husnulirdoq",
                "https://www.linkedin.com/in/husnul-aqib-st-85002454/",
                "https://t.me/husnulirdoq",
                "https://line.me/ti/p/wPdQ66uy2q",
                "https://weixin.qq.com/",
            ):
                self.assertIn(social_url, home)
            for social_label in ("X", "Facebook", "Instagram", "Reddit", "WhatsApp Business", "YouTube", "LinkedIn", "Telegram", "Line", "WeChat"):
                self.assertIn(f'aria-label="{social_label}"', home)
            self.assertIn('href="mailto:info@garanggati.web.id"', home)
            self.assertIn(">info@garanggati.web.id</a>", home)
            self.assertTrue((output_directory / "posts/public-post/index.html").is_file())
            self.assertFalse((output_directory / "posts/draft-post/index.html").exists())
            article_html = (output_directory / "posts/public-post/index.html").read_text(encoding="utf-8")
            self.assertIn('data-share-article', article_html)
            self.assertIn(
                'data-share-url="https://garanggati.web.id/posts/public-post/'
                '?utm_source=article_share&amp;utm_medium=social'
                '&amp;utm_campaign=article_share"',
                article_html,
            )
            self.assertIn(
                '<link rel="canonical" href="https://garanggati.web.id/posts/public-post/">',
                article_html,
            )
            self.assertIn('"@type":"BlogPosting"', article_html)
            self.assertIn('"datePublished":"2026-01-02"', article_html)
            self.assertIn('data-share-status role="status" aria-live="polite"', article_html)
            self.assertNotIn("bauval.org", article_html)
            self.assertNotIn("adsterra", article_html)
            posts = json.loads((output_directory / "posts.json").read_text(encoding="utf-8"))
            self.assertEqual([post["slug"] for post in posts], ["public-post"])
            admin_page = output_directory / "admin/index.html"
            self.assertTrue(admin_page.is_file())
            admin_html = admin_page.read_text(encoding="utf-8")
            self.assertNotIn("G-9XYG7QZPFV", admin_html)
            self.assertIn("Masuk admin", admin_html)
            self.assertIn('aria-label="Garanggati, halaman utama"', admin_html)
            self.assertIn('<span class="brand-mark" aria-hidden="true">✳</span>', admin_html)
            self.assertIn('<a class="footer-brand" href="/">Garanggati</a>', admin_html)
            self.assertIn("Firebase Authentication", admin_html)
            self.assertIn('role="toolbar" aria-label="Pemformatan artikel"', admin_html)
            self.assertIn('contenteditable="true"', admin_html)
            self.assertNotIn("Tulis Markdown", admin_html)
            self.assertIn("Ringkasan ini tampil di kartu artikel sebelum dibuka.", admin_html)
            self.assertIn("Impor tulisan dari Codespaces", admin_html)
            self.assertIn("Tulisan di Firestore tidak ditimpa.", admin_html)
            self.assertNotIn('id="post-slug"', admin_html)
            self.assertIn('<select id="post-category" required>', admin_html)
            self.assertIn('<option value="Filsafat">Filsafat</option>', admin_html)
            shop_page = output_directory / "shop/index.html"
            self.assertTrue(shop_page.is_file())
            shop_html = shop_page.read_text(encoding="utf-8")
            self.assertIn("Lihat toko di Shopee", shop_html)
            self.assertIn("https://shopee.co.id/garanggatishop#product_list", shop_html)
            self.assertIn("Lihat toko di TikTok", shop_html)
            self.assertIn("https://vt.tiktok.com/ZSpbfegqy/", shop_html)
            self.assertIn("Lihat toko di Blibli", shop_html)
            self.assertIn("https://blibli.onelink.me/GNtk/hav3xy4g", shop_html)
            self.assertIn("Lihat toko di Lazada", shop_html)
            self.assertIn("https://www.lazada.co.id/shop/garanggati-shop/", shop_html)
            sitemap = ET.parse(output_directory / "sitemap.xml")
            locations = {element.text for element in sitemap.findall(".//{*}loc")}
            self.assertEqual(
                locations,
                {
                    "https://garanggati.web.id/",
                    "https://garanggati.web.id/shop/",
                    "https://garanggati.web.id/posts/public-post/",
                },
            )

    def test_markdown_content_is_sanitized(self):
        result = build.render_markdown(
            '<script>alert(1)</script>\n\n<a href="javascript:alert(1)">tautan</a>'
        )
        self.assertNotIn("<script", result)
        self.assertNotIn("javascript:", result)
        self.assertIn("tautan", result)

    def test_firestore_posts_query_filters_to_published_documents(self):
        response_data = [
            {
                "document": {
                    "name": "projects/ruang-41bfe/databases/(default)/documents/posts/public-post",
                    "fields": {
                        "title": {"stringValue": "Tulisan publik"},
                        "slug": {"stringValue": "public-post"},
                        "date": {"stringValue": "2026-01-02"},
                        "category": {"stringValue": "Bahasa"},
                        "excerpt": {"stringValue": "Ringkasan."},
                        "body": {"stringValue": "<p>Isi.</p>"},
                        "published": {"booleanValue": True},
                    },
                }
            },
            {"readTime": "2026-01-02T00:00:00Z"},
        ]
        captured_request = {}

        def fake_urlopen(request, timeout):
            captured_request["request"] = request
            captured_request["timeout"] = timeout
            return io.BytesIO(json.dumps(response_data).encode("utf-8"))

        with patch.object(build.urllib.request, "urlopen", side_effect=fake_urlopen):
            posts = build.fetch_firestore_posts()

        query = json.loads(captured_request["request"].data)["structuredQuery"]
        field_filter = query["where"]["fieldFilter"]
        self.assertEqual(field_filter["field"]["fieldPath"], "published")
        self.assertEqual(field_filter["op"], "EQUAL")
        self.assertEqual(field_filter["value"], {"booleanValue": True})
        self.assertEqual(posts[0]["slug"], "public-post")
        self.assertEqual(captured_request["timeout"], 30)

    def test_firestore_query_failure_fails_instead_of_dropping_posts(self):
        failure = urllib.error.HTTPError(
            "https://firestore.googleapis.com/",
            403,
            "PERMISSION_DENIED",
            None,
            io.BytesIO(b'{"error":{"message":"Missing or insufficient permissions."}}'),
        )
        with patch.object(build.urllib.request, "urlopen", side_effect=failure):
            with self.assertRaisesRegex(RuntimeError, r"Firestore posts query gagal \(HTTP 403\)"):
                build.fetch_firestore_posts()


if __name__ == "__main__":
    unittest.main()
