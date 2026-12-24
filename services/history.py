class AddRecordCommand:
    """新增用電紀錄的命令。"""

    def __init__(self, db, record):
        self.db = db
        self.record = record.copy()
        self.record_id = None
        self.saved_record = None

    def execute(self):
        # 第一次執行：新增紀錄
        if self.record_id is None:
            self.record_id = self.db.add_record(self.record)
            self.saved_record = self.db.get_record(self.record_id)

        # Redo：使用原本的 ID 還原紀錄
        else:
            self.db.restore_record(self.saved_record)

        return self.record_id

    def undo(self):
        if self.record_id is not None:
            return self.db.delete_record(self.record_id)
        return False


class DeleteRecordCommand:
    """刪除用電紀錄的命令。"""

    def __init__(self, db, record_id):
        self.db = db
        self.record_id = record_id
        self.saved_record = None

    def execute(self):
        # 第一次刪除前，先保存完整紀錄
        if self.saved_record is None:
            self.saved_record = self.db.get_record(self.record_id)

        if self.saved_record is None:
            return False

        return self.db.delete_record(self.record_id)

    def undo(self):
        if self.saved_record is not None:
            self.db.restore_record(self.saved_record)
            return True
        return False


class HistoryManager:
    """管理命令歷史，提供 Undo 與 Redo。"""

    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []

    def execute(self, command):
        """執行命令，並記錄操作歷史。"""
        result = command.execute()

        if result is not False and result is not None:
            self.undo_stack.append(command)
            self.redo_stack.clear()

        return result

    def undo(self):
        """復原上一步操作。"""
        if not self.undo_stack:
            return False

        command = self.undo_stack[-1]

        if command.undo():
            self.undo_stack.pop()
            self.redo_stack.append(command)
            return True

        return False

    def redo(self):
        """重新執行已復原的操作。"""
        if not self.redo_stack:
            return False

        command = self.redo_stack[-1]
        result = command.execute()

        if result is not False and result is not None:
            self.redo_stack.pop()
            self.undo_stack.append(command)
            return True

        return False

    def can_undo(self):
        return len(self.undo_stack) > 0

    def can_redo(self):
        return len(self.redo_stack) > 0
