from tortoise import fields
from tortoise.models import Model
from datetime import datetime, timezone
import uuid, secrets



class Client(Model):
    id = fields.IntField(pk=True)
    username = fields.TextField(null=False)
    password = fields.TextField(null=False)
    url = fields.TextField(null=True)
    token = fields.CharField(default=lambda: secrets.token_hex(16), unique=True, index=True, max_length=32)
    is_admin = fields.BooleanField(default=False)
    is_active = fields.BooleanField(default=True)
    tasks: fields.ReverseRelation["Tasks"]

    class Meta:
        table = "client"


class Account(Model):
    id = fields.IntField(pk=True)
    username = fields.CharField(max_length=100, unique=True, null=False)
    is_active = fields.BooleanField(default=True)
    balance = fields.BigIntField(default=0)
    api_key = fields.CharField(max_length=100, null=False)     
    last_used_at = fields.DatetimeField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    tasks: fields.ReverseRelation["Tasks"]

    class Meta:
        table = "account"
     
    def set_last_usage(self):
        self.last_used_at = datetime.now(timezone.utc)
 

class Tasks(Model):
    id = fields.IntField(pk=True)
    task_id = fields.UUIDField(default=uuid.uuid4, unique=True, index=True)
    api_task_id = fields.UUIDField(null=True)
    
    type = fields.CharField(max_length=20)
    status = fields.CharField(
        max_length=20, 
        choices=[("pending", "pending"), ("starting", "starting"), ("processing", "processing"), ("success", "success"), ("failed", "failed"), ("retry", "retry")],
        default='pending'
    )
    parameters_json = fields.JSONField()
    metadata = fields.JSONField(default=dict)
    result = fields.JSONField(default=list)
    is_delivered = fields.BooleanField(default=False)
    
    created_at = fields.DatetimeField(auto_now_add=True)
    started_at = fields.DatetimeField(null=True)
    finished_at = fields.DatetimeField(null=True)
    delivered_at = fields.DatetimeField(null=True)
    retries = fields.IntField(default=0)
    
    client: fields.ForeignKeyRelation[Client] = fields.ForeignKeyField(
        'models.Client', related_name='tasks'
    )
    account: fields.ForeignKeyRelation[Account] = fields.ForeignKeyField(
        'models.Account', related_name='tasks', null=True
    )

    class Meta:
        table = "tasks"

    def update_datetime(self):
        current_time = datetime.now(timezone.utc)
        if self.status == 'processing' and self.started_at is None:
            self.started_at = current_time
        elif self.status in ['success', 'failed'] and self.finished_at is None:
            self.finished_at = current_time
        elif self.is_delivered and self.delivered_at is None:
            self.delivered_at = current_time
