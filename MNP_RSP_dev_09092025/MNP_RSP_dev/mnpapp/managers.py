from django.contrib.auth.models import (
    BaseUserManager
)


# class UserManager(BaseUserManager):
#      def create_user(self, MAV_userid, password=None, **extra_fields):
     
#        if not MAV_userid:
#             raise ValueError('userid is required')
     
#        email=self.normalize_email(MAV_userid)
#        user = self.model(MAV_userid,**extra_fields)
#        user.set_password(password)
#        user.save(using=self._db)
#        return user


#      def create_superuser(self, MAV_userid, password=None, **extra_fields):
#         user = self.create_user(
#             email=email,
#             password=password,
#             **extra_fields

#         )
#         user.is_admin = True
#         user.save(using=self._db)
#         return user
class MyUserManager(BaseUserManager):
    def create_user(self, MAV_userid, password=None, **extra_fields):
        if not MAV_userid:
            raise ValueError('MAV_userid is required')

        user = self.model(MAV_userid=MAV_userid, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user


    def create_superuser(self,MAV_userid , password, **extra_fields):
        user = self.create_user(
            MAV_userid=MAV_userid,
            password=password,
            **extra_fields

        )

        user = self.create_user(MAV_userid, password, **extra_fields)
        user.is_admin = True
        user.save(using=self._db)
        return user
 