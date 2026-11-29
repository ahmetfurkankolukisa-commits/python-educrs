logged_in = False
is_admin = True
if logged_in:
    if is_admin:
        print("Admin page")
    else:
        print("Home page")
else:
    print("Please log in")
