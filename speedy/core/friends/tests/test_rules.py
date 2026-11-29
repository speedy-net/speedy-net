"""
Test cases for the permission rules of the friends app of Speedy Core.
"""
from django.conf import settings as django_settings

if (django_settings.TESTS):
    if (django_settings.LOGIN_ENABLED):
        from django.contrib.auth.models import AnonymousUser

        from friendship.models import Friend

        from speedy.core.base.test.models import SiteTestCase
        from speedy.core.base.test.decorators import only_on_sites_with_login

        from speedy.core.accounts.test.user_factories import ActiveUserFactory

        from speedy.core.blocks.models import Block

        from speedy.core.friends.rules import friendship_request_sent, friendship_request_received, are_friends


        @only_on_sites_with_login
        class RequestRulesOnlyEnglishTestCase(SiteTestCase):
            """
            Tests the friends.request permission rule, run only once (in English) since it is language-independent.
            """

            def set_up(self):
                """
                Create two active users for the tests.
                """
                super().set_up()
                self.user = ActiveUserFactory()
                self.other_user = ActiveUserFactory()

            def test_user_can_send_request_to_other_user(self):
                """
                Asserts the user has permission to send a friendship request to the other user.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.request', obj=self.other_user), expr2=True)

            def test_user_cannot_send_request_to_other_user_if_blocked(self):
                """
                Asserts neither user has permission to send a friendship request to the other user, after the other user has blocked them.
                """
                Block.objects.block(blocker=self.other_user, blocked=self.user)
                self.assertIs(expr1=self.user.has_perm(perm='friends.request', obj=self.other_user), expr2=False)
                self.assertIs(expr1=self.other_user.has_perm(perm='friends.request', obj=self.user), expr2=False)

            def test_user_cannot_send_request_to_himself(self):
                """
                Asserts the user has no permission to send a friendship request to themselves.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.request', obj=self.user), expr2=False)

            def test_user_cannot_send_second_request(self):
                """
                Asserts the user has no permission to send a friendship request to the other user after they are already friends.
                """
                Friend.objects.add_friend(from_user=self.user, to_user=self.other_user)
                self.assertIs(expr1=self.user.has_perm(perm='friends.request', obj=self.other_user), expr2=False)


        @only_on_sites_with_login
        class ViewRequestsRulesOnlyEnglishTestCase(SiteTestCase):
            """
            Tests the friends.view_requests permission rule, run only once (in English) since it is language-independent.
            """

            def set_up(self):
                """
                Create two active users for the tests.
                """
                super().set_up()
                self.user = ActiveUserFactory()
                self.other_user = ActiveUserFactory()

            def test_user_cannot_view_incoming_requests_for_other_user(self):
                """
                Asserts the user has no permission to view another user's incoming friendship requests.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.view_requests', obj=self.other_user), expr2=False)

            def test_user_can_view_incoming_requests(self):
                """
                Asserts the user has permission to view their own incoming friendship requests.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.view_requests', obj=self.user), expr2=True)


        @only_on_sites_with_login
        class ViewFriendListRulesOnlyEnglishTestCase(SiteTestCase):
            """
            Tests the friends.view_friend_list permission rule, run only once (in English) since it is language-independent.
            """

            def set_up(self):
                """
                Create two active users and an anonymous user for the tests.
                """
                super().set_up()
                self.user = ActiveUserFactory()
                self.other_user = ActiveUserFactory()
                self.anonymous_user = AnonymousUser()

            def test_user_can_view_his_own_friend_list(self):
                """
                Asserts the user has permission to view their own friend list.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.view_friend_list', obj=self.user), expr2=True)

            def test_user_can_view_another_user_friend_list(self):
                """
                Asserts any user can view another user's friend list on Speedy Net. Skipped on Speedy Match.
                """
                if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID):
                    self.assertIs(expr1=self.user.has_perm(perm='friends.view_friend_list', obj=self.other_user), expr2=True)
                elif (django_settings.SITE_ID == django_settings.SPEEDY_MATCH_SITE_ID):
                    self.skipTest(reason="This test is irrelevant in Speedy Match.")
                else:
                    raise NotImplementedError("Unsupported SITE_ID.")

            def test_user_cannot_view_another_user_friend_list(self):
                """
                Asserts the user has no permission to view another user's friend list on Speedy Match, since friend lists are irrelevant there. Skipped on Speedy Net, since friend lists are always visible.
                """
                if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID):
                    self.skipTest(reason="This test is irrelevant in Speedy Net.")
                elif (django_settings.SITE_ID == django_settings.SPEEDY_MATCH_SITE_ID):
                    self.assertIs(expr1=self.user.has_perm(perm='friends.view_friend_list', obj=self.other_user), expr2=False)
                else:
                    raise NotImplementedError("Unsupported SITE_ID.")

            def test_anonymous_user_can_view_friend_list(self):
                """
                Asserts an anonymous user has permission to view a user's friend list on Speedy Net. Skipped on Speedy Match.
                """
                if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID):
                    self.assertIs(expr1=self.anonymous_user.has_perm(perm='friends.view_friend_list', obj=self.user), expr2=True)
                elif (django_settings.SITE_ID == django_settings.SPEEDY_MATCH_SITE_ID):
                    self.skipTest(reason="This test is irrelevant in Speedy Match.")
                else:
                    raise NotImplementedError("Unsupported SITE_ID.")

            def test_anonymous_user_cannot_view_friend_list(self):
                """
                Asserts an anonymous user has no permission to view a user's friend list on Speedy Match. Skipped on Speedy Net, since friend lists are always visible.
                """
                if (django_settings.SITE_ID == django_settings.SPEEDY_NET_SITE_ID):
                    self.skipTest(reason="This test is irrelevant in Speedy Net.")
                elif (django_settings.SITE_ID == django_settings.SPEEDY_MATCH_SITE_ID):
                    self.assertIs(expr1=self.anonymous_user.has_perm(perm='friends.view_friend_list', obj=self.user), expr2=False)
                else:
                    raise NotImplementedError("Unsupported SITE_ID.")

        @only_on_sites_with_login
        class RemoveRulesOnlyEnglishTestCase(SiteTestCase):
            """
            Tests the friends.remove permission rule, run only once (in English) since it is language-independent.
            """

            def set_up(self):
                """
                Create two active users and make them friends.
                """
                super().set_up()
                self.user = ActiveUserFactory()
                self.other_user = ActiveUserFactory()
                Friend.objects.add_friend(from_user=self.user, to_user=self.other_user).accept()

            def test_user_can_remove_other_user(self):
                """
                Asserts the user has permission to remove the other user as a friend.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.remove', obj=self.other_user), expr2=True)

            def test_other_user_can_remove_user(self):
                """
                Asserts the other user has permission to remove the user as a friend.
                """
                self.assertIs(expr1=self.other_user.has_perm(perm='friends.remove', obj=self.user), expr2=True)

            def test_user_cannot_remove_himself(self):
                """
                Asserts the user has no permission to remove themselves as a friend.
                """
                self.assertIs(expr1=self.user.has_perm(perm='friends.remove', obj=self.user), expr2=False)

            def test_user_cannot_remove_other_user_if_not_friends(self):
                """
                Asserts the user has no permission to remove the other user as a friend once they are no longer friends.
                """
                Friend.objects.remove_friend(from_user=self.user, to_user=self.other_user)
                self.assertIs(expr1=self.user.has_perm(perm='friends.remove', obj=self.other_user), expr2=False)


        @only_on_sites_with_login
        class FriendshipRequestRulesOnlyEnglishTestCase(SiteTestCase):
            """
            Tests the friendship_request_sent, friendship_request_received and are_friends predicates, run only once (in English) since they are language-independent.
            """

            def set_up(self):
                """
                Create two active users for the tests.
                """
                super().set_up()
                self.user = ActiveUserFactory()
                self.other_user = ActiveUserFactory()

            def test_friendship_request_sent_false(self):
                """
                Asserts friendship_request_sent is False in both directions when no friendship request was sent.
                """
                self.assertIs(expr1=friendship_request_sent(user=self.user, other_user=self.other_user), expr2=False)
                self.assertIs(expr1=friendship_request_sent(user=self.other_user, other_user=self.user), expr2=False)

            def test_friendship_request_sent_true(self):
                """
                Asserts friendship_request_sent is True only from the user who sent the friendship request to the other user, and False in the opposite direction.
                """
                Friend.objects.add_friend(from_user=self.user, to_user=self.other_user)
                self.assertIs(expr1=friendship_request_sent(user=self.user, other_user=self.other_user), expr2=True)
                self.assertIs(expr1=friendship_request_sent(user=self.other_user, other_user=self.user), expr2=False)

            def test_friendship_request_received_false(self):
                """
                Asserts friendship_request_received is False in both directions when no friendship request was received.
                """
                self.assertIs(expr1=friendship_request_received(user=self.user, other_user=self.other_user), expr2=False)
                self.assertIs(expr1=friendship_request_received(user=self.other_user, other_user=self.user), expr2=False)

            def test_friendship_request_received_true(self):
                """
                Asserts friendship_request_received is True only for the user who received the friendship request, and False in the opposite direction.
                """
                Friend.objects.add_friend(from_user=self.other_user, to_user=self.user)
                self.assertIs(expr1=friendship_request_received(user=self.user, other_user=self.other_user), expr2=True)
                self.assertIs(expr1=friendship_request_received(user=self.other_user, other_user=self.user), expr2=False)

            def test_are_friends_false(self):
                """
                Asserts are_friends is False in both directions when the users are not friends.
                """
                self.assertIs(expr1=are_friends(user=self.user, other_user=self.other_user), expr2=False)
                self.assertIs(expr1=are_friends(user=self.other_user, other_user=self.user), expr2=False)

            def test_are_friends_true(self):
                """
                Asserts are_friends is True in both directions once the friendship request has been accepted.
                """
                Friend.objects.add_friend(from_user=self.user, to_user=self.other_user).accept()
                self.assertIs(expr1=are_friends(user=self.user, other_user=self.other_user), expr2=True)
                self.assertIs(expr1=are_friends(user=self.other_user, other_user=self.user), expr2=True)


