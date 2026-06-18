# report/management/commands/delete_generated_data.py

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from report.models import Report, Category, ProductionType, ProductionMonth
from dynamic_table.models import TableDefinition, FieldDefinition, Record
from custom_dashboard.models import Department, FormDefinition, FormField, FormRecord


class Command(BaseCommand):
    help = '刪除所有通過 generate_eastern_han_data 生成的東漢末年背景假數據'

    def add_arguments(self, parser):
        parser.add_argument(
            '--keep-admin',
            action='store_true',
            help='保留 caocao 管理員帳號（預設刪除）',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('⚠️  開始刪除東漢末年背景假數據...'))

        keep_admin = options.get('keep_admin', False)

        # 刪除順序：從子表到父表（避免外鍵約束）

        # 1. report app
        pm_count = ProductionMonth.objects.all().delete()[0]
        pt_count = ProductionType.objects.all().delete()[0]
        cat_count = Category.objects.all().delete()[0]
        rpt_count = Report.objects.all().delete()[0]
        self.stdout.write(f'  ✅ report app: 刪除 ProductionMonth({pm_count}) + ProductionType({pt_count}) + Category({cat_count}) + Report({rpt_count})')

        # 2. dynamic_table app
        rec_count = Record.objects.all().delete()[0]
        fd_count = FieldDefinition.objects.all().delete()[0]
        td_count = TableDefinition.objects.all().delete()[0]
        self.stdout.write(f'  ✅ dynamic_table app: 刪除 Record({rec_count}) + FieldDefinition({fd_count}) + TableDefinition({td_count})')

        # 3. custom_dashboard app
        fr_count = FormRecord.objects.all().delete()[0]
        ff_count = FormField.objects.all().delete()[0]
        f_def_count = FormDefinition.objects.all().delete()[0]
        dept_count = Department.objects.all().delete()[0]
        self.stdout.write(f'  ✅ custom_dashboard app: 刪除 FormRecord({fr_count}) + FormField({ff_count}) + FormDefinition({f_def_count}) + Department({dept_count})')

        # 4. 刪除管理員（可選）
        if not keep_admin:
            try:
                u = User.objects.get(username='caocao')
                u.delete()
                self.stdout.write(f'  ✅ 已刪除管理員帳號: caocao')
            except User.DoesNotExist:
                pass

        self.stdout.write(self.style.SUCCESS('\n✅ 所有東漢末年假數據已清除完畢！'))
