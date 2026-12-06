from database import initialize_database, register_user, login_user, get_total_users
from database import check_users_columns

check_users_columns()

print("ALL IMPORTS SUCCESSFUL")
print("Total users:", get_total_users())




