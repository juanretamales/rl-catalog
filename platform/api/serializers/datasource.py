from rest_framework import serializers
from core.models import DataSource, Tag, Organization, DataDomain

class DataSourceListSerializer(serializers.ModelSerializer):
    """
    ES: Serializador optimizado para listas de DataSources.
    EN: Serializer optimized for listing DataSources.
    """
    class Meta:
        model = DataSource
        fields = ["id", "code", "name", "description", "status", "created_at"]


class DataSourceDetailSerializer(serializers.ModelSerializer):
    """
    ES: Serializador detallado para visualizar un DataSource.
    EN: Detailed serializer for viewing a DataSource.
    """
    tags = serializers.SerializerMethodField()

    class Meta:
        model = DataSource
        fields = "__all__"

    def get_tags(self, obj) -> list[int]:
        return [tag.id for tag in obj.active_tags]


class DataSourceWriteSerializer(serializers.ModelSerializer):
    """
    ES: Serializador para crear y actualizar DataSources.
    EN: Serializer for creating and updating DataSources.
    """
    created_by = serializers.PrimaryKeyRelatedField(read_only=True)
    tags = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.exclude(status=Tag.Status.DELETED),
        required=False
    )
    organizations = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Organization.objects.all(),
        required=False
    )
    data_domains = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=DataDomain.objects.all(),
        required=False
    )

    class Meta:
        model = DataSource
        fields = "__all__"

    def validate(self, attrs):
        from django.core.exceptions import ValidationError as DjangoValidationError
        
        excluded_model_fields = ["tags", "organizations", "data_domains"]
        model_attrs = {k: v for k, v in attrs.items() if k not in excluded_model_fields}
        instance = self.instance or self.Meta.model(**model_attrs)
        
        if self.instance:
            for attr, value in model_attrs.items():
                setattr(instance, attr, value)
                    
        try:
            instance.clean()
        except DjangoValidationError as e:
            if hasattr(e, "message_dict"):
                raise serializers.ValidationError(e.message_dict)
            raise serializers.ValidationError(list(e.messages))
            
        # Synchronize back any fields that might have been normalized or modified by clean().
        # This is especially important for PATCH (partial update) where a field might not be in attrs
        # but clean() modifies it and we want to save that modification.
        for field in instance._meta.fields:
            attr = field.name
            if attr != "id" and hasattr(instance, attr):
                # We always sync if it was in attrs originally.
                # If it wasn't in attrs, we only sync if its value differs from self.instance 
                # (meaning clean() changed it, so we must save the side-effect).
                if attr in attrs:
                    attrs[attr] = getattr(instance, attr)
                elif self.instance and getattr(instance, attr) != getattr(self.instance, attr):
                    attrs[attr] = getattr(instance, attr)
                elif not self.instance:
                    # On create, just pull everything populated by clean()
                    attrs[attr] = getattr(instance, attr)
                    
        return attrs

    def create(self, validated_data):
        creator = None
        request = self.context.get("request")
        if request and request.user:
            creator = request.user

        tags = validated_data.pop("tags", [])
        organizations = validated_data.pop("organizations", [])
        data_domains = validated_data.pop("data_domains", [])
        
        from core.services.datasource import CreateDataSourceService
        
        datasource = CreateDataSourceService.execute(
            creator=creator,
            base_data=validated_data,
            organizations=organizations,
            domains=data_domains
        )
        
        if tags:
            datasource.tags.set(tags)
            
        return datasource

    def update(self, instance, validated_data):
        from core.services.datasource import UpdateDataSourceService
        
        service_kwargs = {
            "datasource": instance,
            "base_data": validated_data
        }
        
        if "organizations" in validated_data:
            service_kwargs["organizations"] = validated_data.pop("organizations")
            
        if "data_domains" in validated_data:
            service_kwargs["data_domains"] = validated_data.pop("data_domains")
            
        if "tags" in validated_data:
            service_kwargs["tags"] = validated_data.pop("tags")
        
        return UpdateDataSourceService.execute(**service_kwargs)


class DataSourceSummarySerializer(serializers.ModelSerializer):
    """
    ES: Serializador para resúmenes de DataSource.
    EN: Serializer for DataSource summaries.
    """
    class Meta:
        model = DataSource
        fields = ["id", "code", "name", "status"]
