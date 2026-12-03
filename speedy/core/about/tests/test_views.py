"""
Test cases for the about page view of Speedy Core.
"""
from django.conf import settings as django_settings

if (django_settings.TESTS):
    import random

    from speedy.core.base.test import tests_settings
    from speedy.core.base.test.models import SiteTestCase
    from speedy.core.base.test.decorators import only_on_sites_with_login
    from speedy.core.base.tests.test_views import StaticBaseViewTestCaseMixin
    from speedy.core.accounts.test.mixins import SpeedyCoreAccountsModelsMixin

    if (django_settings.LOGIN_ENABLED):
        from speedy.core.accounts.test.user_factories import ActiveUserFactory, InactiveUserFactory, SpeedyNetInactiveUserFactory


    class AboutViewOnlyEnglishTestCase(StaticBaseViewTestCaseMixin, SpeedyCoreAccountsModelsMixin, SiteTestCase):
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

        def set_up(self):
            """
            Creates a user in a randomly chosen activation state (active, inactive, or Speedy Net-inactive), only on sites with login.
            """
            super().set_up()
            if (django_settings.LOGIN_ENABLED):
                self.random_choice = random.choice([1, 2, 3])
                if (self.random_choice == 1):
                    self.user = ActiveUserFactory()
                elif (self.random_choice == 2):
                    self.user = InactiveUserFactory()
                elif (self.random_choice == 3):
                    self.user = SpeedyNetInactiveUserFactory()
                else:
                    raise NotImplementedError("Invalid random choice.")
                self.assert_models_count(
                    entity_count=1,
                    user_count=1,
                    user_email_address_count={"1": 1, "2": 0, "3": 1}[str(self.random_choice)],
                    confirmed_email_address_count={"1": 1, "2": 0, "3": 1}[str(self.random_choice)],
                    unconfirmed_email_address_count=0,
                )

        @only_on_sites_with_login
        def test_user_can_access_page(self):
            """
            Asserts a logged in user can access the page and that it uses the expected template.
            """
            self.client.login(username=self.user.slug, password=tests_settings.USER_PASSWORD)
            r = self.client.get(path=self.page_url)
            self.assertEqual(first=r.status_code, second=200)
            self.assertTemplateUsed(response=r, template_name=self.template_name)

        @only_on_sites_with_login
        def test_user_non_canonical_path_redirects_permanently_to_canonical_path(self):
            """
            Tests that a logged in user requesting the page with an extra query string is redirected permanently (301) to the canonical page URL.
            """
            self.client.login(username=self.user.slug, password=tests_settings.USER_PASSWORD)
            r = self.client.get(path=self.page_url + '?utm_source=test')
            self.assertRedirects(response=r, expected_url=self.page_url, status_code=301, target_status_code=200)


