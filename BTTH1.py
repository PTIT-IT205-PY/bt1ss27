import logging
import os
from abc import ABC, abstractmethod

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, account_name):
        self._account_number = account_number
        self._account_name = self._normalize_name(account_name)
        self.__balance = 0.0

    @property
    def account_number(self):
        return self._account_number

    @property
    def account_name(self):
        return self._account_name

    @account_name.setter
    def account_name(self, value):
        self._account_name = self._normalize_name(value)

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, new_balance):
        self.__balance = float(new_balance)

    def _normalize_name(self, name):
        return " ".join(name.strip().split()).upper()

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, account_name, interest_rate):
        super().__init__(account_number, account_name)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount):
        if amount <= 0:
            logging.debug("So tien nap phai lon hon 0 VND.")
            return False
        self._set_balance(self.balance + amount)
        return True

    def withdraw(self, amount):
        if amount <= 0:
            logging.debug("So tien rut phai lon hon 0 VND.")
            return False
        penalty_fee = amount * 0.02
        total_deduction = amount + penalty_fee
        if self.balance < total_deduction:
            logging.debug(f"Khong du so du. So tien can tru (gom 2% phi): {total_deduction:,.0f} VND.")
            return False
        self._set_balance(self.balance - total_deduction)
        return penalty_fee

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number, account_name, credit_limit):
        super().__init__(account_number, account_name)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount):
        if amount <= 0:
            logging.debug("So tien nap phai lon hon 0 VND.")
            return False
        self._set_balance(self.balance + amount)
        return True

    def withdraw(self, amount):
        if amount <= 0:
            logging.debug("So tien rut phai lon hon 0 VND.")
            return False
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vuot qua han muc thau chi cho phep!")
        self._set_balance(self.balance - amount)
        return 0


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            return amount * 0.01
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, account_name, interest_rate):
        super().__init__(account_number, account_name, interest_rate)


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[He thong VNPay]: Dang ket noi toi tai khoan {account.account_number}...")
        return account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[He thong Viettel Money]: Dang xu ly giao dich bao mat cho {account.account_name}...")
        return account.withdraw(amount)


def process_payment(payment_gateway, account, amount):
    if not hasattr(payment_gateway, "execute_pay"):
        raise AttributeError("Cong thanh toan khong hop le hoac chua duoc tich hop!")
    return payment_gateway.execute_pay(account, amount)


def open_new_account(accounts):
    print("--- CHON LOAI TAI KHOAN ---")
    print("1. Savings Account (Tai khoan Tiet kiem)")
    print("2. Credit Account (Tai khoan Tin dung)")
    print("3. Hybrid Account (Tai khoan Da nang)")
    type_choice = input("Chon loai tai khoan (1-3): ").strip()

    acc_num = input("Nhap so tai khoan 10 chu so: ").strip()
    if not BaseAccount.validate_account_number(acc_num):
        logging.debug("So tai khoan khong hop le! Phai gom dung 10 chu so.")
        return None

    if any(acc.account_number == acc_num for acc in accounts):
        logging.debug("So tai khoan nay da ton tai trong he thong.")
        return None

    name = input("Nhap nen chu tai khoan: ")

    if type_choice == "1":
        rate = float(input("Nhap lai suat nam (vi du 0.05): ").strip())
        new_acc = SavingsAccount(acc_num, name, rate)
        print(f"Mo tai khoan Tiet kiem thanh cong! Chu tai khoan: {new_acc.account_name}")
        return new_acc
    elif type_choice == "2":
        limit = float(input("Nhap han muc tin dung (VND): ").strip())
        new_acc = CreditAccount(acc_num, name, limit)
        print(f"Mo tai khoan Tin dung thanh cong! Chu tai khoan: {new_acc.account_name}")
        return new_acc
    elif type_choice == "3":
        rate = float(input("Nhap lai suat nam (vi du 0.05): ").strip())
        new_acc = HybridAccount(acc_num, name, rate)
        print(f"Mo tai khoan Da nang Hybrid thanh cong! Chu tai khoan: {new_acc.account_name}")
        return new_acc
    else:
        logging.debug("Lua chon loai tai khoan sai quy dinh.")
        return None


def view_account_info(current_account):
    if not current_account:
        logging.debug("He thong chua co thong tin tai khoan. Vui loai mo tai khoan o Chuc nang 1 truoc.")
        return

    print("--- THONG TIN TAI KHOAN HIEN TAI ---")
    print(f"Loai tai khoan : {current_account.__class__.__name__}")
    print(f"Ngan hang       : {current_account.bank_name}")
    print(f"So tai khoan   : {current_account.account_number}")
    print(f"Chu tai khoan   : {current_account.account_name}")
    print(f"So du           : {current_account.balance:,.0f} VND")
    
    if isinstance(current_account, SavingsAccount):
        print(f"Lai suat        : {current_account.interest_rate * 100}% / nam")
    if isinstance(current_account, CreditAccount):
        print(f"Han muc tin dung: {current_account.credit_limit:,.0f} VND")

    print("--- THU TU KE THUA (MRO) CUA LOP ---")
    for idx, cls in enumerate(current_account.__class__.__mro__, 1):
        print(f" [{idx}] {cls.__name__}")


def perform_transaction(current_account):
    if not current_account:
        logging.debug("Chua kich hoat tai khoan nao de giao dich.")
        return

    print("--- GIAO DICH NAP / RUT TIEN ---")
    print("1. Nap tien")
    print("2. Rut tien")
    tx_choice = input("Chon giao dich (1-2): ").strip()
    amount = float(input("Nhap so tien giao dịch: ").strip())

    if tx_choice == "1":
        success = current_account.deposit(amount)
        if success:
            print(f"Nap tien thanh cong! So tien nap: {amount:,.0f} VND")
            if isinstance(current_account, HybridAccount):
                reward = current_account.cashback_reward(amount)
                if reward > 0:
                    current_account._set_balance(current_account.balance + reward)
                    print(f"[Uu dai Premium]: Ban duoc hoan tien 1% ({reward:,.0f} VND) vao tai khoan!")
            print(f"So du moi: {current_account.balance:,.0f} VND")

    elif tx_choice == "2":
        try:
            fee = current_account.withdraw(amount)
            if fee is not False:
                print("Rut tien thanh cong!")
                print(f"So tien rut: {amount:,.0f} VND")
                if fee > 0:
                    print(f"Phi phat rut truoc han (2%): {fee:,.0f} VND")
                print(f"So du hien tai: {current_account.balance:,.0f} VND")
        except ValueError as e:
            logging.debug(str(e))


def apply_interest_periodic(current_account):
    if not current_account:
        logging.debug("Chua kich hoat tai khoan nao.")
        return

    if hasattr(current_account, 'apply_interest'):
        print("--- TINH LAI DINH KY ---")
        print(f"So du truoc tinh lai: {current_account.balance:,.0f} VND")
        interest = current_account.apply_interest()
        print(f"Lai suat nam: {current_account.interest_rate * 100}%")
        print(f"Tien lai nhan duoc: +{interest:,.0f} VND")
        print(f"So du moi sau khi cong lai: {current_account.balance:,.0f} VND")
    else:
        logging.debug("Tinh nang khong ho tro cho loai tai khoan nay.")


def check_overloading_features(current_account, accounts):
    if not current_account:
        logging.debug("Can kich hoat tai khoan hien tai truoc.")
        return
    
    other_accs = [acc for acc in accounts if acc.account_number != current_account.account_number]
    if not other_accs:
        logging.debug("He thong khong co tai khoan doi ung nao khac de so sanh hoac gop.")
        return

    print("--- DONG BO & SO SANH TAI KHOAN (OPERATOR OVERLOADING) ---")
    print(f"Tai khoan hien tai (A): {current_account.account_name} (So du: {current_account.balance:,.0f} VND)")
    print("Danh sach tai khoan doi ung:")
    for i, acc in enumerate(other_accs):
        print(f" [{i}] STK: {acc.account_number} | Ten: {acc.account_name} | So du: {acc.balance:,.0f} VND")
    
    target_idx = int(input("Chon so thu tu tai khoan doi ung (B): ").strip())
    target_account = other_accs[target_idx]

    is_less = current_account < target_account
    relation = "NHO HON" if is_less else "LON HON HOAC BANG"
    print(f"[Ket qua So sanh (__lt__)]: So du tai khoan A {relation} so du tai khoan B.")

    total_sum = current_account + target_account
    print(f"[Ket qua Tong hop (__add__)]: Tong so tien so huu cua ca 2 tai khoan la: {total_sum:,.0f} VND.")

    invalid_sum = current_account.__add__("Chuoi van ban loi")
    if invalid_sum == NotImplemented:
        logging.debug("He thong danh chan thanh cong doi tuong la! Ket qua tra ve NotImplemented.")


def process_duck_typing_payment(current_account):
    if not current_account:
        logging.debug("Chua chon tai khoan thuc hien thanh toan.")
        return

    print("--- THANH TOAN HOA DON QUA CONG TRUNG GIAN ---")
    print("1. Thanh toan qua VNPay")
    print("2. Thanh toan qua Viettel Money")
    print("3. Gia lap loi Cong thanh toan (Kiem thu loi AttributeError)")
    gateway_choice = input("Chon cong thanh toan (1-3): ").strip()
    bill_amount = float(input("Nhap so tien hoa don: ").strip())

    if gateway_choice == "1":
        gateway = VNPayGateway()
    elif gateway_choice == "2":
        gateway = ViettelMoneyGateway()
    elif gateway_choice == "3":
        gateway = object()
    else:
        logging.debug("Chon sai cong giao dich.")
        return

    try:
        fee_status = process_payment(gateway, current_account, bill_amount)
        if fee_status is not False:
            print("Xac thuc thanh toan bang Duck Typing thanh cong!")
            print(f"Tai khoan da thanh toan hoa don gia tri: {bill_amount:,.0f} VND.")
            print(f"So du moi: {current_account.balance:,.0f} VND.")
    except AttributeError as e:
        logging.debug(str(e))
    except ValueError as e:
        logging.debug(str(e))

accounts_list = []
active_account = None

while True:
    print("===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
    if active_account:
        print(f"-> Dang chon: {active_account.account_name} ({active_account.__class__.__name__}) | So du: {active_account.balance:,.0f} VND")
    else:
        print("-> Dang chon: Chua ko tai khoan nao duoc chon.")
    print("1. Mo tai khoan moi (Chon loai tai khoan)")
    print("2. Xem thong tin & Kiem tra thu tu ke thua (MRO)")
    print("3. Giao dich Nap / Rut tien & Tinh diem thuong (Da hinh)")
    print("4. Tich luy / Ap dung lai suat dinh ky")
    print("5. Kiem tra tinh nang gop tai khoan & So sanh (Overloading)")
    print("6. Thanh toan hoa don qua Cong trung gian (Duck Typing)")
    print("7. Thoat chuong trinh")
    print("==============================================")
    
    user_choice = input("Chon chuc nang (1-7): ").strip()

    if user_choice == "1":
        result_account = open_new_account(accounts_list)
        if result_account:
            accounts_list.append(result_account)
            active_account = result_account

    elif user_choice == "2":
        view_account_info(active_account)

    elif user_choice == "3":
        perform_transaction(active_account)

    elif user_choice == "4":
        apply_interest_periodic(active_account)

    elif user_choice == "5":
        check_overloading_features(active_account, accounts_list)

    elif user_choice == "6":
        process_duck_typing_payment(active_account)

    elif user_choice == "7":
        print("Cam on da trai nghiem he thong Vietcombank Digibank Pro Simulator!")
        break
    else:
        logging.debug("Lua chon khong hop le, vui long chon tu 1 den 7.")