from django.http import HttpResponse
from django.contrib.auth import logout
import logging
import traceback
middleware_data = {}
logger = logging.getLogger(__name__)




class SessionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        from mnpapp.models import session_mgmt, login_history
        session_key = request.session.session_key
        if session_key and request.user.is_authenticated:
            if not session_mgmt.objects.filter(username = request.user, session_key = session_key).exists():
                import datetime
                login_history.objects.filter(username = request.user,session_key = session_key).update(logout_date_time = datetime.datetime.now())
                logout(request)
                html_content = """
                        <!DOCTYPE html>
                        <html lang="en">
                        <head>
                            <meta charset="UTF-8">
                            <meta name="viewport" content="width=device-width, initial-scale=1.0">
                            <title>Session Conflict</title>
                            <style>
                                body {
                                    font-family: Arial, sans-serif;
                                    background: #f4f6f8;
                                    display: flex;
                                    align-items: center;
                                    justify-content: center;
                                    height: 100vh;
                                    margin: 0;
                                }
                                .container {
                                    background: white;
                                    padding: 40px;
                                    border-radius: 8px;
                                    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
                                    text-align: center;
                                    max-width: 500px;
                                    width: 100%;
                                }
                                h1 {
                                    color: #d9534f;
                                }
                                p {
                                    margin: 20px 0;
                                    font-size: 16px;
                                    color: #555;
                                }
                                .button {
                                    display: inline-block;
                                    padding: 10px 20px;
                                    background-color: #007bff;
                                    color: white;
                                    text-decoration: none;
                                    border-radius: 5px;
                                    font-size: 16px;
                                    transition: background-color 0.3s ease;
                                }
                                .button:hover {
                                    background-color: #0056b3;
                                }
                            </style>
                        </head>
                        <body>
                            <div class="container">
                                <h1>Session Conflict Detected</h1>
                                <p>It looks like you're logged in from another device or session. Please log in again to continue, or contact support if you need immediate assistance.</p>
                                <a href="/login/" class="button">Login Again</a>
                            </div>
                        </body>
                        </html>
                        """
                return HttpResponse(html_content)
        response = self.get_response(request)
        return response

    
def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def extract_browser_and_os(user_agent_string):
    # Check if user agent string is provided
    if not user_agent_string:
        return 'Unknown', 'Unknown'

    # List of common browser names
    browsers = ['Chrome', 'Firefox', 'Safari', 'Edge', 'Opera', 'Internet Explorer']

    # List of common operating systems
    operating_systems = ['Windows', 'Macintosh', 'Linux', 'Android', 'iOS']

    browser_name = 'Unknown'
    browser_version = 'Unknown'
    os_name = 'Unknown'

    # Iterate through the list of browsers
    for browser in browsers:
        if browser in user_agent_string:
            # Extract browser name
            browser_name = browser

            # Extract browser version (assuming it follows the browser name)
            version_index = user_agent_string.find(browser) + len(browser) + 1
            browser_version = user_agent_string[version_index:].split(' ')[0]
            break

    # Iterate through the list of operating systems
    for os in operating_systems:
        if os in user_agent_string:
            # Extract OS name
            os_name = os
            break

    return f'{browser_name} {browser_version}', os_name


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user_agent_string = request.META.get('HTTP_USER_AGENT', 'Unknown')
        browser_details, os_details = extract_browser_and_os(user_agent_string)
        client_ip = get_client_ip(request)
        global middleware_data
        middleware_data['browser_details'] = browser_details
        middleware_data['os_details'] = os_details

        if 'user_id' in request.session:
            middleware_data['user_id'] = request.session['user_id']
        else:
            middleware_data['user_id'] = request.user
        middleware_data['ip'] = client_ip

        response = self.get_response(request)
        return response


from django.utils.timezone import now

class CustomFormatter(logging.Formatter):
    def format(self, record):
        import datetime
        current_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if record.exc_info:
            exc_type, exc_value, exc_traceback = record.exc_info
            exception_details = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
            log_message = f"{record.getMessage()}\nException: {exception_details}"
        else:
            log_message = record.getMessage()
        
        # fetch data from the global variable
        browser_details = middleware_data.get('browser_details', 'Unknown')
        os_details = middleware_data.get('os_details', 'Unknown')
        user_id = middleware_data.get('user_id', 'Unknown')
        ip = middleware_data.get('ip', 'Unknown')
        
        formatted_message = f'Date:- {current_datetime}, Username:- {user_id}, ip:- {ip}, Browser: {browser_details}, OS: {os_details} \nLog Message: {log_message}'
        
        return formatted_message
  
