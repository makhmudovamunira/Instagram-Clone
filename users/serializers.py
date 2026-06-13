from django.core.validators import FileExtensionValidator
from rest_framework import serializers
from django.db.models import Q
from django.contrib.auth.password_validation import validate_password
from shared.utility import check_email_or_phone, check_user_type
from rest_framework.exceptions import ValidationError, NotFound , PermissionDenied
from users.models import User, VIA_EMAIL, VIA_PHONE,NEW, CODE_VERIFIED, DONE, PHOTO_STEP
from shared.utility import send_email
from django.core.exceptions import ValidationError
from rest_framework_simplejwt.serializers import TokenObtainSerializer, TokenRefreshSerializer
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import AccessToken
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import update_last_login





class SignupSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email_phone_number'] = serializers.CharField(required=False)


    class Meta:
        model = User
        fields = ('id', 'auth_type', 'auth_status')
        extra_kwargs = {
            'auth_type': {'required': False, 'read_only': True},
            'auth_status': {'required': False, 'read_only': True},
        }


    def create(self, validated_data):
        user = super(SignupSerializer, self).create(validated_data)
        print(user)
        if user.auth_type==VIA_EMAIL:
            code = user.create_verify_code(VIA_EMAIL)
            print(code)
            send_email(user.email, code)
        elif user.auth_type==VIA_PHONE:
            code = user.create_verify_code(VIA_PHONE)
            print(code)
            send_email(user.email, code)
            # send_phone_code(user.phone_number, code)
        user.save()
        return user

    def validate(self,data):
        super(SignupSerializer, self).validate(data)
        data = self.auth_validate(data)
        return data

    @staticmethod
    def auth_validate(data):
        print(data)
        user_input = str(data.get("email_phone_number")).lower()
        input_type = check_email_or_phone(user_input)
        if input_type == "email":
            data = {
                'email': user_input,
                'auth_type': VIA_EMAIL,
            }
        elif input_type == "phone":
            data = {
                'phone_number': user_input,
                'auth_type':VIA_PHONE
            }
        elif input_type is None:
            data = {
                'success': False,
                'message':'You must send email or phone number',
            }
            raise ValidationError(data)
        print('data', data)
        return data

    def validate_email_phone_number(self, value):
        value=value.lower()
        if value and User.objects.filter(email=value).exists():
            data={
                'success': False,
                'message': 'Email already registered',
            }
            raise ValidationError(data)
        elif value and User.objects.filter(phone_number=value).exists():
            data={
                'success': False,
                'message': 'Phone number already registered',
            }
            raise ValidationError(data)
        return value

    def to_representation(self, instance):
        print('to_representation', instance)
        data = super(SignupSerializer, self).to_representation(instance)
        data.update(instance.token())
        return data

class ChangeUserInformation(serializers.Serializer):
    first_name = serializers.CharField(required=True, write_only=True)
    last_name = serializers.CharField(required=True, write_only=True)
    username = serializers.CharField(required=True, write_only=True)
    password = serializers.CharField(required=True, write_only=True)
    confirm_password = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        password = data.get('password', None)
        confirm_password = data.get('confirm_password', None)
        if password != confirm_password:
            raise ValidationError({
                "message": "Passwords must match"
            })
        if password:
            validate_password(password)
            validate_password(confirm_password)
        return data

    def validate_username(self, username):
        if len(username) < 5 or len(username) > 30:
            raise ValidationError({
                "message": "Username must be between 5 and 30 characters long"
            })
        if username.isdigit():
            raise ValidationError({
                "message": "Username is entirely numeric"
            })
        return username

    def validate_first_name(self, first_name):
        if len(first_name) < 5 or len(first_name) > 30:
            raise ValidationError({
                "message": "First name must be between 5 and 30 characters long"
            })
        if first_name.isdigit():
            raise ValidationError({
                "message": "First name is entirely numeric"
            })
        return first_name

    def validate_last_name(self, last_name):
        if len(last_name) < 5 or len(last_name) > 30:
            raise ValidationError({
                "message": "Last name must be between 5 and 30 characters long"
            })
        if last_name.isdigit():
            raise ValidationError({
                "message": "Last name is entirely numeric"
            })
        return last_name

    def update(self, instance, validated_data):
        instance.first_name = validated_data.get("first_name", instance.first_name)
        instance.last_name = validated_data.get("last_name", instance.last_name)
        instance.username = validated_data.get("username", instance.username)
        instance.password = validated_data.get("password", instance.password)
        if validated_data.get("password"):
            instance.set_password(validated_data.get("password"))
        if instance.auth_status == CODE_VERIFIED:
            instance.auth_status = DONE
        instance.save()
        return instance

class ChangeUserPhotoSerializer(serializers.Serializer):
    photo = serializers.ImageField( validators=[FileExtensionValidator(allowed_extensions =['jpg', 'jpeg','heif'])])

    def update(self, instance, validated_data):
        photo = validated_data.get("photo", None)
        if photo :
            instance.photo = photo
            instance.auth_status = PHOTO_STEP
            instance.save()
        return instance

class LoginSerializer(TokenObtainSerializer):
    def __init__(self, *args, **kwargs):
        super(LoginSerializer, self).__init__(*args, **kwargs)
        self.fields['userinput'] = serializers.CharField(required=True)
        self.fields['username'] = serializers.CharField(required=False, read_only=True)

    def auth_validate(self, data):
        user_input = data.get('userinput')
        if check_user_type(user_input)=="username":
            username = user_input
        elif check_user_type(user_input)=="email":
            user = self.get_user(mail__iexact=user_input)
            username = user.username
        elif check_user_type(user_input)=="phone_number":
            user = self.get_user(phone_number__iexact=user_input)
            username = user.username
        else:
            data = {
                'success': True,
                'message':'You must be enter email, username or phone number '
            }
            raise ValidationError(data)
        authentication_kwargs={
            self.username_field: username,
            'password': data['password'],
        }
        #user statusini tekshirish kerak
        current_user = User.objects.filter(username__iexact=username).first()
        if current_user is not None  and current_user in [NEW, CODE_VERIFIED]:
            raise ValidationError({
                'success': False,
                'nessage':"Siz ro'yhatdan to'liq o'tmagansiz"
            })
        user = authenticate(**authentication_kwargs)
        if user is not None:
            self.user = user
        else:
            raise ValidationError({
                'success': False,
                'message':'Wrong username or password, please try again'
            })

    def validate(self, data):
        self.auth_validate(data)
        if self.user.auth_status not in [DONE, PHOTO_STEP]:
            raise PermissionDenied("Siz login qila olmaysiz. Ruxsatingiz yo'q")
        data = self.user.token()
        data['auth_status']=self.user.auth_status
        data['full_name']=self.user.full_name
        return data


    def get_user(self, **kwargs):
        user = User.objects.filter(**kwargs)
        if not user.exists():
            raise ValidationError({
                'message': 'User not found'
            })
        return user.first()

class LoginRefreshSerializer(TokenRefreshSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)
        access_token_instance = AccessToken(data['access'])
        user_id = access_token_instance['user_id']
        user = get_object_or_404(User, id=user_id)
        update_last_login(None, user)
        return data

class LogOutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

class ForgotPasswordSerializer(serializers.Serializer):
    email_or_phone = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        email_or_phone = attrs.get('email_or_phone', None)
        if email_or_phone is None:
            raise ValidationError({
                "success": False,
                "message": "Please enter your email address"
            })
        user = User.objects.filter(Q(username=email_or_phone) | Q(email=email_or_phone))
        if not user.exists():
            raise NotFound("User not found")
        attrs['user'] = user.first()
        return attrs

class ResetPasswordSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    password = serializers.CharField(write_only=True, required=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, required=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'password', 'confirm_password')

    def validate(self, data):
        password = data.get('password', None)
        confirm_password = data.get('confirm_password', None)
        if password != confirm_password:
            raise ValidationError({
                "success": False,
                "message": "Passwords must match"
            })
        if password:
            validate_password(password)
        return data
    def update(self, instance, validated_data):
        password = validated_data.pop('password')
        instance.set_password(password)
        return super(ResetPasswordSerializer, self).update(instance, validated_data)

