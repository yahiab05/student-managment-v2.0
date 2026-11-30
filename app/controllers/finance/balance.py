from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QDate

from app.view import TableType, create_table_model
from app.models import ModelName, get_model
from app.utils import get_combo_manager, ReportType, ComboName, load_gui, UiPath, set_header_resize_mode
from app.ui.ui_forms import BalanceUI


class BalanceLogic(QWidget, BalanceUI):
    def __init__(self, parent=None):
        super().__init__(parent)

        load_gui(UiPath.FINANCE, "solde.ui", self)

        self.model = None
        self.combo_manager = get_combo_manager
        self.manager = get_model(ModelName.BALANCE)
        self.income_manager = get_model(ModelName.INCOME)
        self.expenses_manager = get_model(ModelName.EXPENSES)

        self.setup_table()
        self.reset()
        self.populate_combo()
        self.setup()

    def setup(self):
        self.search_btn.clicked.connect(self.show_table)
        self.reset_btn.clicked.connect(self.reset)
        self.printing_btn.clicked.connect(lambda: self.export(ReportType.PRINT))
        self.export_btn.clicked.connect(lambda: self.export(ReportType.EXCEL))

    def setup_table(self):
        self.model = create_table_model(TableType.BALANCE)

        self.tbl.setModel(self.model)

        self.tbl.hideColumn(self.model.ID_COLUMN)
        
        set_header_resize_mode(self.tbl, self.model)
        
    def populate_combo(self):
        self.combo_manager.update_combo(self.way, ComboName.WAY_PAYMENT)

    def show_table(self):
        op = None if self.operatore.currentText() == "" else self.operatore.currentText()
        price = None if self.price_input.value() == 0 else self.price_input.value()
        from_date = self.du.date().toPyDate()
        to_date = self.to.date().toPyDate()
        way = None if self.way.currentText() == "" else self.way.currentText() 

        data = self.manager.get_balance(
            way=way, 
            from_date=from_date, 
            to_date=to_date, 
            price=price, 
            operator=op
            )
        
        self.set_totals(
            way=way, 
            from_date=from_date, 
            to_date=to_date, 
            price=price, 
            operator=op
            )
        
        self.model.refresh(data)
        self.tbl.repaint()

    def set_totals(self, way=None, from_date=None, to_date=None, price=None, operator=None):
        income_filters, expense_filters = self.manager.db.get_filters(
            way_payment=way, 
            from_date=from_date, 
            to_date=to_date, 
            price=price, 
            operator=operator
        )
        
        total_expenses, total_income = self.expenses_manager.get_total(expense_filters), self.income_manager.get_total(income_filters) 
        balance = self.manager.calculate_balance(total_income, total_expenses)
        
        self.total_out.setText(str(round(total_expenses, 3)))
        self.total_in.setText(str(round(total_income, 3)))
        self.solde.setText(str(round(balance, 3)))

    def reset(self):
        self.operatore.setCurrentIndex(-1)
        self.price_input.setValue(0)
        self.du.setDate(QDate(2000, 1, 1))
        self.to.setDate(QDate.currentDate())
        self.way.setCurrentIndex(-1)
        
    def export(self, output_channel: ReportType):
        data = self.model.get_current_data()
        total_income, total_expenses = self.income_manager.get_total(), self.expenses_manager.get_total()
        balance = self.manager.calculate_balance(total_income, total_expenses)
        
        self.manager.set_dynamic_metadata(
            total_income, total_expenses, balance, data
            )
        
        self.manager.export_data(
            report_type=output_channel, 
            parent=self
            )
