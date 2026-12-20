"""
Base test case mixins for the views of Speedy Core.
"""
from django.conf import settings as django_settings

if (django_settings.TESTS):
    import random

    from django.utils import translation

    from speedy.core.base.test import tests_settings
    from speedy.core.base.test.mixins import TestCaseMixin
    from speedy.core.base.test.models import SiteTestCase
    from speedy.core.base.test.decorators import only_on_sites_with_login
    from speedy.core.accounts.test.mixins import SpeedyCoreAccountsModelsMixin

    if (django_settings.LOGIN_ENABLED):
        from speedy.core.accounts.test.user_factories import InactiveUserFactory, ActiveUserFactory, SpeedyNetInactiveUserFactory


    class DisallowedUserAgentsTestCaseMixin(TestCaseMixin):
        """
        A mixin for test cases which test that old browser user agents are denied.

        Test cases using this mixin must set `self.page_url` (the URL path of a page which is accessible to visitors) in `set_up`.
        """

        def test_visitor_with_old_chrome_user_agent_is_denied(self):
            """
            Asserts a visitor with a user agent of Chrome version 90 gets a 403 Forbidden response.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.0.0 Safari/537.36')
            self.assertEqual(first=r.status_code, second=403)

        def test_visitor_with_old_firefox_user_agent_is_denied(self):
            """
            Asserts a visitor with a user agent of Firefox version 90 gets a 403 Forbidden response.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:90.0) Gecko/20100101 Firefox/90.0')
            self.assertEqual(first=r.status_code, second=403)

        def test_visitor_with_palo_alto_networks_user_agent_is_denied(self):
            """
            Asserts a visitor with a user agent of the Palo Alto Networks scanner gets a 403 Forbidden response on all sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Hello from Palo Alto Networks, find out more about our scans in https://docs-cortex.paloaltonetworks.com/r/1/Cortex-Xpanse/Scanning-activity')
            self.assertEqual(first=r.status_code, second=403)

        def test_visitor_with_chrome_125_user_agent_is_denied_only_on_speedy_net(self):
            """
            Asserts a visitor with a user agent of Chrome version 125 gets a 403 Forbidden response on Speedy Net and a 200 OK response on other sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36')
            self.assertEqual(first=r.status_code, second=(403 if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID) else 200))

        def test_visitor_with_firefox_125_user_agent_is_denied_only_on_speedy_net(self):
            """
            Asserts a visitor with a user agent of Firefox version 125 gets a 403 Forbidden response on Speedy Net and a 200 OK response on other sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0')
            self.assertEqual(first=r.status_code, second=(403 if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID) else 200))

        def test_visitor_with_chrome_138_mobile_user_agent_is_denied_only_on_speedy_net(self):
            """
            Asserts a visitor with a user agent of Chrome version 138 on a mobile device (with "Mobile" before "Safari") gets a 403 Forbidden response on Speedy Net and a 200 OK response on other sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36 (compatible; Google-Read-Aloud; +https://support.google.com/webmasters/answer/1061943)')
            self.assertEqual(first=r.status_code, second=(403 if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID) else 200))

        def test_visitor_with_chrome_138_mobilesafari_user_agent_is_allowed(self):
            """
            Asserts a visitor with a user agent of Chrome version 138 with "MobileSafari" (no space before "Safari") gets a 200 OK response on all sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 MobileSafari/537.36 (compatible; Google-Read-Aloud; +https://support.google.com/webmasters/answer/1061943)')
            self.assertEqual(first=r.status_code, second=200)

        def test_visitor_with_chrome_150_user_agent_is_allowed(self):
            """
            Asserts a visitor with a user agent of Chrome version 150 gets a 200 OK response on all sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36')
            self.assertEqual(first=r.status_code, second=200)

        def test_visitor_with_firefox_150_user_agent_is_allowed(self):
            """
            Asserts a visitor with a user agent of Firefox version 150 gets a 200 OK response on all sites.
            """
            r = self.client.get(path=self.page_url, HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:150.0) Gecko/20100101 Firefox/150.0')
            self.assertEqual(first=r.status_code, second=200)


    if (django_settings.LOGIN_ENABLED):
        class CreateOneUserAndLoginTestCaseMixin(SpeedyCoreAccountsModelsMixin, TestCaseMixin):
            """
            A mixin for test cases on sites with login, which can create a user and log him in.
            """

            def _create_one_user_and_login(self):
                """
                Creates a user in a randomly chosen activation state (active, inactive, or Speedy Net-inactive), logs him in and asserts the database contains only this user. Must be called only on sites with login.
                """
                self.assertIs(expr1=django_settings.LOGIN_ENABLED, expr2=True, msg="This method is only for sites with login.")
                self.random_choice = random.choice([1, 2, 3])
                if (self.random_choice == 1):
                    self.user = ActiveUserFactory()
                elif (self.random_choice == 2):
                    self.user = InactiveUserFactory()
                elif (self.random_choice == 3):
                    self.user = SpeedyNetInactiveUserFactory()
                else:
                    raise NotImplementedError("Invalid random choice.")
                self.client.login(username=self.user.slug, password=tests_settings.USER_PASSWORD)
                self.assert_models_count(
                    entity_count=1,
                    user_count=1,
                    user_email_address_count={"1": 1, "2": 0, "3": 1}[str(self.random_choice)],
                    confirmed_email_address_count={"1": 1, "2": 0, "3": 1}[str(self.random_choice)],
                    unconfirmed_email_address_count=0,
                )


        class UserStaticBaseViewTestCaseMixin(CreateOneUserAndLoginTestCaseMixin, TestCaseMixin):
            """
            A mixin for test cases of static views on sites with login, which tests the page also for a logged in user (in a randomly chosen activation state). The user is created and logged in by each test, and the tests are skipped on sites without login.

            Used only through `StaticBaseViewTestCaseMixin`, which inherits from it on sites with login and defines `self.page_url` and `self.template_name`.
            """

            @only_on_sites_with_login
            def test_user_can_access_page(self):
                """
                Creates a user and logs him in, and asserts he can access the page and that it uses the expected template.
                """
                self._create_one_user_and_login()
                r = self.client.get(path=self.page_url)
                self.assertEqual(first=r.status_code, second=200)
                self.assertTemplateUsed(response=r, template_name=self.template_name)

            @only_on_sites_with_login
            def test_user_non_canonical_path_redirects_permanently_to_canonical_path(self):
                """
                Creates a user and logs him in, and tests that requesting the page with an extra query string redirects permanently (301) to the canonical page URL.
                """
                self._create_one_user_and_login()
                r = self.client.get(path=self.page_url + '?utm_source=test')
                self.assertRedirects(response=r, expected_url=self.page_url, status_code=301, target_status_code=200)


    if (django_settings.LOGIN_ENABLED):
        _static_base_view_test_case_mixin_bases = (DisallowedUserAgentsTestCaseMixin, UserStaticBaseViewTestCaseMixin, TestCaseMixin)
    else:
        _static_base_view_test_case_mixin_bases = (DisallowedUserAgentsTestCaseMixin, TestCaseMixin)


    class StaticBaseViewTestCaseMixin(*_static_base_view_test_case_mixin_bases):
        """
        A mixin for test cases of views which redirect non-canonical paths to the canonical path. On sites with login it also includes the tests of UserStaticBaseViewTestCaseMixin.

        Test cases using this mixin must define `get_page_url` and `get_template_name`. Their results are stored in `self.page_url` and `self.template_name` in `set_up`.
        """

        def get_page_url(self):
            """
            :return: The canonical URL path of the page.
            :raises NotImplementedError: Must be defined in classes inherited from this class.
            """
            raise NotImplementedError("get_page_url must be defined in classes inherited from StaticBaseViewTestCaseMixin.")

        def get_template_name(self):
            """
            :return: The name of the template expected to render the page.
            :raises NotImplementedError: Must be defined in classes inherited from this class.
            """
            raise NotImplementedError("get_template_name must be defined in classes inherited from StaticBaseViewTestCaseMixin.")

        def set_up(self):
            """
            Sets `self.page_url` and `self.template_name` from `get_page_url` and `get_template_name`.
            """
            super().set_up()
            self.page_url = self.get_page_url()
            self.template_name = self.get_template_name()

        def test_visitor_can_access_page(self):
            """
            Asserts a visitor can access the page and that it uses the expected template.
            """
            r = self.client.get(path=self.page_url)
            self.assertEqual(first=r.status_code, second=200)
            self.assertTemplateUsed(response=r, template_name=self.template_name)

        def test_non_canonical_path_redirects_permanently_to_canonical_path(self):
            """
            Tests that requesting the page with an extra query string redirects permanently (301) to the canonical page URL.
            """
            r = self.client.get(path=self.page_url + '?utm_source=test')
            self.assertRedirects(response=r, expected_url=self.page_url, status_code=301, target_status_code=200)

        def test_path_starting_with_2_slashes_redirects_permanently_to_canonical_path(self):
            """
            Tests that requesting the page with a path starting with 2 slashes (for example "//about/") redirects permanently (301) to the canonical page URL.
            """
            # The test client treats a path starting with 2 slashes as a host, so the path is passed in PATH_INFO.
            r = self.client.get(path=self.page_url, PATH_INFO='/' + self.page_url)
            # The target is fetched separately, since assertRedirects would reuse PATH_INFO of this request.
            self.assertRedirects(response=r, expected_url=self.page_url, status_code=301, fetch_redirect_response=False)
            self.assertEqual(first=self.client.get(path=self.page_url).status_code, second=200)

        def test_path_ending_with_2_slashes_redirects_permanently_to_canonical_path(self):
            """
            Tests that requesting the page with a path ending with 2 slashes (for example "/about//") redirects permanently (301) to the canonical page URL.
            """
            r = self.client.get(path=self.page_url, PATH_INFO=self.page_url + '/')
            # The target is fetched separately, since assertRedirects would reuse PATH_INFO of this request.
            self.assertRedirects(response=r, expected_url=self.page_url, status_code=301, fetch_redirect_response=False)
            self.assertEqual(first=self.client.get(path=self.page_url).status_code, second=200)

        def test_path_not_ending_with_a_slash_redirects_permanently_to_canonical_path(self):
            """
            Tests that requesting the page with a path which doesn't end with a slash (for example "/about") redirects permanently (301) to the canonical page URL.
            """
            if (self.page_url == '/'):
                self.skipTest(reason="The main page has no path without a slash.")
            self.assertEqual(first=self.page_url[:-1] + '/', second=self.page_url, msg="The canonical page URL must end with a slash.")
            r = self.client.get(path=self.page_url[:-1])
            self.assertRedirects(response=r, expected_url=self.page_url, status_code=301, target_status_code=200)


    if (django_settings.LOGIN_ENABLED):
        class UserWwwViewTestCaseMixin(CreateOneUserAndLoginTestCaseMixin, TestCaseMixin):
            """
            A mixin for test cases of the "www" welcome page on sites with login, which tests the page also for a logged in user (in a randomly chosen activation state).

            Test cases using this mixin must set `self.client` (a client requesting the "www" host) and `self.www_page_url` in `set_up`.
            """

            @only_on_sites_with_login
            def test_user_can_access_www_page(self):
                """
                Creates a user and logs him in, and asserts he can access the "www" welcome page and that it uses the expected template.
                """
                self._create_one_user_and_login()
                r = self.client.get(path='/')
                self.assertEqual(first=r.status_code, second=200)
                self.assertTemplateUsed(response=r, template_name='www/welcome.html')

            @only_on_sites_with_login
            def test_user_query_string_redirects_permanently_to_www_page(self):
                """
                Creates a user and logs him in, and asserts the "www" page with a query string redirects permanently (301) to the "www" page without it.
                """
                self._create_one_user_and_login()
                r = self.client.get(path='/?utm_source=test')
                self.assertEqual(first=r.status_code, second=301)
                self.assertEqual(first=r['Location'], second=self.www_page_url)


    if (django_settings.LOGIN_ENABLED):
        _www_view_only_english_test_case_bases = (DisallowedUserAgentsTestCaseMixin, UserWwwViewTestCaseMixin, SiteTestCase)
    else:
        _www_view_only_english_test_case_bases = (DisallowedUserAgentsTestCaseMixin, SiteTestCase)


    class WwwViewOnlyEnglishTestCase(*_www_view_only_english_test_case_bases):
        """
        Test the "www" welcome page of the site, handled by LocaleDomainMiddleware (English only, since the "www" page is always in English).
        """

        def set_up(self):
            """
            Sets up the "www" host and the client requesting it.
            """
            super().set_up()
            self.www_host = 'www.{domain}'.format(domain=self.site.domain)
            self.www_page_url = '//{www_host}/'.format(www_host=self.www_host)
            self.client = self.client_class(HTTP_HOST=self.www_host)
            self.page_url = '/'

        def tear_down(self):
            """
            Resets the active language, because requests to language domains activate their language in the current thread and it would leak to the next tests.
            """
            translation.activate(language=django_settings.LANGUAGE_CODE)
            super().tear_down()

        def run_test_domain_without_language_code_redirects_permanently_to_www_page(self, http_host):
            """
            Asserts the given domain of the site without a language code redirects permanently (301) to the "www" page.

            :param http_host: Required. The HTTP host.
            :type http_host: str
            """
            client = self.client_class(HTTP_HOST=http_host)
            r = client.get(path='/')
            self.assertEqual(first=r.status_code, second=301)
            self.assertEqual(first=r['Location'], second=self.www_page_url)

        def run_test_language_domain_is_served_in_language(self, language_code):
            """
            Asserts the domain of the site with the given language code is served in that language (with the main page template) and not with the "www" welcome page.

            :param language_code: Required. The language code, which must be in the languages of the site.
            :type language_code: str
            """
            self.assertIn(member=language_code, container=[code for code, name in django_settings.LANGUAGES])
            http_host = "{language_code}.{domain}".format(language_code=language_code, domain=self.site.domain)
            client = self.client_class(HTTP_HOST=http_host)
            r = client.get(path='/')
            self.assertEqual(first=r.status_code, second=200)
            self.assertEqual(first=r.wsgi_request.LANGUAGE_CODE, second=language_code)
            self.assertNotIn(member='www/welcome.html', container=[template.name for template in r.templates])
            self.assertTemplateUsed(response=r, template_name='main/main_page.html')

        def run_test_language_domain_is_served_in_language_or_redirects_permanently_to_www_page(self, language_code):
            """
            Asserts the domain of the site with the given language code is served in that language on Speedy Net and Speedy Match, and redirects permanently (301) to the "www" page on Speedy Composer and Speedy Mail Software, which only have English and Hebrew.

            :param language_code: Required. The language code.
            :type language_code: str
            """
            http_host = "{language_code}.{domain}".format(language_code=language_code, domain=self.site.domain)
            client = self.client_class(HTTP_HOST=http_host)
            r = client.get(path='/')
            if (django_settings.SITE_ID in {django_settings.SPEEDY_NET_SITE_ID, django_settings.SPEEDY_MATCH_SITE_ID}):
                self.assertIn(member=language_code, container=[code for code, name in django_settings.LANGUAGES])
                self.assertEqual(first=r.status_code, second=200)
                self.assertEqual(first=r.wsgi_request.LANGUAGE_CODE, second=language_code)
                self.assertNotIn(member='www/welcome.html', container=[template.name for template in r.templates])
                self.assertTemplateUsed(response=r, template_name='main/main_page.html')
            elif (django_settings.SITE_ID in {django_settings.SPEEDY_COMPOSER_SITE_ID, django_settings.SPEEDY_MAIL_SOFTWARE_SITE_ID}):
                self.assertNotIn(member=language_code, container=[code for code, name in django_settings.LANGUAGES])
                self.assertEqual(first=r.status_code, second=301)
                self.assertEqual(first=r['Location'], second=self.www_page_url)
            else:
                raise NotImplementedError("Unsupported SITE_ID.")

        def test_visitor_can_access_www_page(self):
            """
            Asserts a visitor can access the "www" welcome page and that it uses the expected template.
            """
            r = self.client.get(path='/')
            self.assertEqual(first=r.status_code, second=200)
            self.assertTemplateUsed(response=r, template_name='www/welcome.html')

        def test_non_canonical_path_redirects_permanently_to_www_page(self):
            """
            Asserts a path other than the root path on the "www" host redirects permanently (301) to the "www" page.
            """
            for path in ['/about/', '/login/', '/zzz/']:
                r = self.client.get(path=path)
                self.assertEqual(first=r.status_code, second=301, msg="{} didn't return 301.".format(path))
                self.assertEqual(first=r['Location'], second=self.www_page_url, msg="{} didn't redirect to the www page.".format(path))
            # Extra slashes are removed first (by RemoveExtraSlashesMiddleware), and then the "www" page is served.
            r = self.client.get(path='/', PATH_INFO='//')
            self.assertRedirects(response=r, expected_url='/', status_code=301, fetch_redirect_response=False)
            self.assertEqual(first=self.client.get(path='/').status_code, second=200)

        def test_query_string_redirects_permanently_to_www_page(self):
            """
            Asserts the "www" page with a query string redirects permanently (301) to the "www" page without it.
            """
            r = self.client.get(path='/?utm_source=test')
            self.assertEqual(first=r.status_code, second=301)
            self.assertEqual(first=r['Location'], second=self.www_page_url)

        def test_domain_without_www_redirects_permanently_to_www_page(self):
            """
            Asserts the domain of the site without "www" redirects permanently (301) to the "www" page.
            """
            client = self.client_class(HTTP_HOST=self.site.domain)
            r = client.get(path='/')
            self.assertEqual(first=r.status_code, second=301)
            self.assertEqual(first=r['Location'], second=self.www_page_url)

        def test_domain_without_language_code_redirects_permanently_to_www_page_1(self):
            """
            Asserts the domain of the site without a language code redirects permanently (301) to the "www" page.
            """
            http_host = "1.{domain}".format(domain=self.site.domain)
            self.run_test_domain_without_language_code_redirects_permanently_to_www_page(http_host=http_host)

        def test_domain_without_language_code_redirects_permanently_to_www_page_2(self):
            """
            Asserts the domain of the site without a language code redirects permanently (301) to the "www" page.
            """
            http_host = "{labels}.{domain}".format(labels=".".join([str(i) for i in range(1, random.randint(2, 6) + 1)]), domain=self.site.domain)
            self.run_test_domain_without_language_code_redirects_permanently_to_www_page(http_host=http_host)

        def test_english_domain_is_served_in_english(self):
            """
            Asserts the English domain of the site ("en") is served in English on all sites.
            """
            language_code = 'en'
            self.run_test_language_domain_is_served_in_language(language_code=language_code)

        def test_hebrew_domain_is_served_in_hebrew(self):
            """
            Asserts the Hebrew domain of the site ("he") is served in Hebrew on all sites.
            """
            language_code = 'he'
            self.run_test_language_domain_is_served_in_language(language_code=language_code)

        def test_french_domain_is_served_in_french_or_redirects_permanently_to_www_page(self):
            """
            Asserts the French domain of the site ("fr") is served in French on Speedy Net and Speedy Match, and redirects permanently (301) to the "www" page on Speedy Composer and Speedy Mail Software, which only have English and Hebrew.
            """
            language_code = 'fr'
            self.run_test_language_domain_is_served_in_language_or_redirects_permanently_to_www_page(language_code=language_code)

        def test_german_domain_is_served_in_german_or_redirects_permanently_to_www_page(self):
            """
            Asserts the German domain of the site ("de") is served in German on Speedy Net and Speedy Match, and redirects permanently (301) to the "www" page on Speedy Composer and Speedy Mail Software, which only have English and Hebrew.
            """
            language_code = 'de'
            self.run_test_language_domain_is_served_in_language_or_redirects_permanently_to_www_page(language_code=language_code)

        def test_cantonese_domain_is_served_in_cantonese_or_redirects_permanently_to_www_page(self):
            """
            Asserts the Cantonese domain of the site ("zh-yue") is served in Cantonese on Speedy Net and Speedy Match, and redirects permanently (301) to the "www" page on Speedy Composer and Speedy Mail Software, which only have English and Hebrew.
            """
            language_code = 'zh-yue'
            self.run_test_language_domain_is_served_in_language_or_redirects_permanently_to_www_page(language_code=language_code)


