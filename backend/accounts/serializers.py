from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    role_display = serializers.CharField(source="get_role_display", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "telefono",
            "role",
            "role_display",
            "is_active",
        ]
        read_only_fields = ["id", "role_display"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "first_name",
            "last_name",
            "telefono",
            "role",
        ]

    def validate_role(self, value):
        # Por seguridad, el registro público solo permite 'visitante' o 'usuario'
        request = self.context.get("request")
        is_admin = bool(
            request
            and request.user
            and request.user.is_authenticated
            and (request.user.is_superuser or getattr(request.user, "role", None) == "admin")
        )
        if not is_admin and value not in ("visitante", "usuario"):
            raise serializers.ValidationError(
                "Solo un Administrador puede asignar los roles 'admin' o 'gestor'."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        role = validated_data.get("role", "visitante")
        user = User(**validated_data, role=role)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")
        user = authenticate(request=self.context.get("request"), username=username, password=password)
        if not user:
            raise serializers.ValidationError("Credenciales inválidas.")
        if not user.is_active:
            raise serializers.ValidationError("La cuenta de usuario está inactiva.")
        attrs["user"] = user
        return attrs