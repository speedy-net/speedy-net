"""
Test cases for the about page view of Speedy Core.
"""
from django.conf import settings as django_settings

if (django_settings.TESTS):
    from speedy.core.base.test.models import SiteTestCase
    from speedy.core.base.tests.test_views import StaticBaseViewTestCaseMixin

    if (django_settings.LOGIN_ENABLED):
        from speedy.core.base.tests.test_views import UserStaticBaseViewTestCaseMixin

        _about_view_test_case_bases = (StaticBaseViewTestCaseMixin, UserStaticBaseViewTestCaseMixin, SiteTestCase)
    else:
        _about_view_test_case_bases = (StaticBaseViewTestCaseMixin, SiteTestCase)


    class AboutViewOnlyEnglishTestCase(*_about_view_test_case_bases):
        """
        Test the about page view (English only, since the about page doesn't depend on the language).
        """

        def get_page_url(self):
            """
            :return: The canonical URL path of the page.
            """
            return '/about/'

        def get_template_name(self):
            """
            :return: The name of the template expected to render the page.
            """
            return 'about/about.html'


