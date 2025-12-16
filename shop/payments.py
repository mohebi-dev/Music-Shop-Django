# payments.py - فایل جدید
import requests
from django.conf import settings


class ZarinPalPayment:
    def __init__(self):
        self.merchant_id = getattr(settings, 'ZARINPAL_MERCHANT_ID', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx')
        self.sandbox = getattr(settings, 'ZARINPAL_SANDBOX', True)

        if self.sandbox:
            self.request_url = "https://sandbox.zarinpal.com/pg/rest/WebGate/PaymentRequest.json"
            self.verify_url = "https://sandbox.zarinpal.com/pg/rest/WebGate/PaymentVerification.json"
            self.start_pay_url = "https://sandbox.zarinpal.com/pg/StartPay/"
        else:
            self.request_url = "https://api.zarinpal.com/pg/rest/WebGate/PaymentRequest.json"
            self.verify_url = "https://api.zarinpal.com/pg/rest/WebGate/PaymentVerification.json"
            self.start_pay_url = "https://www.zarinpal.com/pg/StartPay/"

    def create_payment_request(self, amount, description, callback_url, email="", mobile=""):
        """ایجاد درخواست پرداخت"""
        data = {
            "MerchantID": self.merchant_id,
            "Amount": amount,
            "Description": description,
            "CallbackURL": callback_url,
        }

        if email:
            data["Email"] = email
        if mobile:
            data["Mobile"] = mobile

        try:
            response = requests.post(self.request_url, json=data)
            result = response.json()

            if result['Status'] == 100:
                return {
                    'success': True,
                    'authority': result['Authority'],
                    'payment_url': f"{self.start_pay_url}{result['Authority']}"
                }
            else:
                return {
                    'success': False,
                    'error_code': result['Status'],
                    'error_message': self.get_error_message(result['Status'])
                }

        except Exception as e:
            return {
                'success': False,
                'error_message': str(e)
            }

    def verify_payment(self, authority, amount):
        """بررسی وضعیت پرداخت"""
        data = {
            "MerchantID": self.merchant_id,
            "Authority": authority,
            "Amount": amount
        }

        try:
            response = requests.post(self.verify_url, json=data)
            result = response.json()

            if result['Status'] == 100:
                return {
                    'success': True,
                    'ref_id': result['RefID'],
                    'status': 'paid'
                }
            elif result['Status'] == 101:
                return {
                    'success': True,
                    'status': 'already_verified'
                }
            else:
                return {
                    'success': False,
                    'error_code': result['Status'],
                    'error_message': self.get_error_message(result['Status'])
                }

        except Exception as e:
            return {
                'success': False,
                'error_message': str(e)
            }

    def get_error_message(self, error_code):
        """پیام خطاهای زرین‌پال"""
        errors = {
            -1: "اطلاعات ارسال شده ناقص است",
            -2: "IP یا مرچنت کد پذیرنده صحیح نیست",
            -3: "رقم باید بالای 100 تومان باشد",
            -4: "سطح تأیید پذیرنده پایین تر از سطح نقره ای است",
            -11: "درخواست مورد نظر یافت نشد",
            -12: "امکان ویرایش درخواست میسر نیست",
            -21: "هیچ نوع عملیات مالی برای این تراکنش یافت نشد",
            -22: "تراکنش ناموفق می باشد",
            -33: "رقم تراکنش با رقم پرداخت شده مطابقت ندارد",
            -34: "سقف تقسیم تراکنش از لحاظ تعداد یا رقم عبور نموده است",
            -40: "اجازه دسترسی به متد مربوطه وجود ندارد",
            -41: "اطلاعات ارسال شده مربوط به AdditionalData غیرمعتبر می باشد",
            -42: "مدت زمان معتبر طول عمر شناسه پرداخت باید بین 30 دقیقه تا 45 روز باشد",
            -54: "درخواست مورد نظر آرشیو شده است",
            100: "عملیات با موفقیت انجام شد",
            101: "عملیات پرداخت موفق بوده و قبلا تایید پرداخت انجام شده است"
        }
        return errors.get(error_code, "خطای ناشناخته رخ داده است")