from rest_framework import serializers
from core.models.classification import Classification, ClassificationOption, DataSourceClassification, DataSourceFieldClassification
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError as DRFValidationError

class ClassificationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo Classification.
    EN: Serializer for the Classification model.
    """
    class Meta:
        model = Classification
        fields = "__all__"


class ClassificationOptionSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo ClassificationOption.
    EN: Serializer for the ClassificationOption model.
    """
    class Meta:
        model = ClassificationOption
        fields = "__all__"


class DataSourceClassificationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceClassification.
    EN: Serializer for the DataSourceClassification model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourceClassification
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["created_by"] = request.user
        try:
            return super().create(validated_data)
        except DjangoValidationError as e:
            raise DRFValidationError(e.message_dict if hasattr(e, 'message_dict') else {'error': e.messages})


class DataSourceFieldClassificationSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para el modelo DataSourceFieldClassification.
    EN: Serializer for the DataSourceFieldClassification model.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = DataSourceFieldClassification
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")
        if request and request.user:
            validated_data["created_by"] = request.user
        try:
            return super().create(validated_data)
        except DjangoValidationError as e:
            raise DRFValidationError(e.message_dict if hasattr(e, 'message_dict') else {'error': e.messages})
