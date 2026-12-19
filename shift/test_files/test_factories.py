from django.contrib.auth.models import User
from django.test import TestCase

from ..factories import EmployeeFactory, RoleFactory, UserFactory
from ..models import Employee


class FactoryPersistenceTest(TestCase):
    def test_user_factory_saves_hashed_password(self):
        user = UserFactory()

        self.assertTrue(User.objects.get(pk=user.pk).check_password("password123"))

    def test_employee_factory_saves_roles(self):
        roles = RoleFactory.create_batch(2)

        employee = EmployeeFactory(roles=roles)

        self.assertCountEqual(Employee.objects.get(pk=employee.pk).roles.all(), roles)
