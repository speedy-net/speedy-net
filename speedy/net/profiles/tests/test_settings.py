"""
Test cases for the Django settings of Speedy Net.
"""
from django.conf import settings as django_settings

if (django_settings.TESTS):
    if (django_settings.LOGIN_ENABLED):
        from speedy.core.base.test.decorators import only_on_speedy_net
        from speedy.core.base.test.models import SiteTestCase


        @only_on_speedy_net
        class SettingsOnlyEnglishTestCase(SiteTestCase):
            """
            Tests Speedy Net specific Django settings values, in English.
            """

            def test_require_login_on_user_profile_and_friend_list_views_is_false(self):
                """
                Tests that REQUIRE_LOGIN_ON_USER_PROFILE_AND_FRIEND_LIST_VIEWS is False by default in Speedy Net, so that anonymous visitors can view user profiles and friend lists.
                """
                self.assertIs(expr1=django_settings.REQUIRE_LOGIN_ON_USER_PROFILE_AND_FRIEND_LIST_VIEWS, expr2=False)


