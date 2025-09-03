from django.urls import path

from home.views import next_slide, add_text_input, download_qa_entries, delete_all_users

urlpatterns = [
    path("next_slide", next_slide, name="next_slide"),
    path("add_text_input", add_text_input, name="add_text_input"),
    #path("load_new_style", load_new_style, name="load_new_style"),
    path('download-qa/', download_qa_entries, name='download_qa'),
    path('delete-users/', delete_all_users, name='delete_all_users'),
]