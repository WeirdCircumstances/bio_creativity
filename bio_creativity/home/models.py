import uuid

from django.shortcuts import render
from wagtail.admin.panels import FieldPanel
from wagtail.fields import StreamField
from django.db import models

from wagtail.models import Page

from home import blocks


class UserModel(models.Model):
    user_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference_number = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    session_data = models.JSONField(null=True, blank=True)

    def __str__(self):
        return str(self.user_id)

class PageModel(models.Model):
    page_title = models.CharField(max_length=100)

    def __str__(self):
        return self.page_title

class QAModel(models.Model):
    user = models.ForeignKey(
        UserModel,
        on_delete=models.CASCADE,
        related_name='qa_entries'
    )
    page = models.ForeignKey(
        PageModel,
        on_delete=models.CASCADE,
        related_name='qa_entries'
    )
    slide_title = models.CharField()
    work_instructions = models.TextField()
    answers = models.JSONField(null=True, blank=True)
    score = models.IntegerField(null=True, blank=True)
    start_time = models.CharField(null=True, blank=True)
    stop_time = models.CharField(null=True, blank=True)
    passed_time = models.CharField(null=True, blank=True)

    def __str__(self):
        return self.slide_title


class HomePage(Page):
    parent_page_types = []  # 'home.HomePage'

    main = StreamField([
        ('home', blocks.HomePageBlock()),
    ], null=True, max_num=1, use_json_field=True)


    content_panels = Page.content_panels + [
        FieldPanel('main'),
    ]

    def serve(self, request, *args, **kwargs):

        # ergibt jedes Mal einen neuen User, wenn die Startseite aufgerufen wird
        request.session['user_id'] = str(uuid.uuid4())
        print("HOME: Neue User-ID generiert:", request.session['user_id'])

        # if 'user_id' not in request.session:
        #     request.session['user_id'] = str(uuid.uuid4())
        #     print("HOME: Neue User-ID generiert:", request.session['user_id'])
        # else:
        #     print("HOME: Vorhandene User-ID:", request.session['user_id'])


        # # Hole oder erstelle passenden UserModel-Eintrag
        # user_obj, created = UserModel.objects.get_or_create(
        #     user_id=request.session['user_id']
        # )
        #
        # if created:
        #     print("Neuer UserModel-Eintrag angelegt:", user_obj)
        # else:
        #     print("UserModel bereits vorhanden:", user_obj)

        # Optional: Sessiondaten updaten
        # user_obj.session_data = {
        #     'user_agent': request.META.get('HTTP_USER_AGENT'),
        #     'ip': request.META.get('REMOTE_ADDR'),
        # }
        # user_obj.save()

        return render(request, self.get_template(request), {
            'page': self
        })


class QuestionSequencePage(Page):
    parent_page_types = ['home.HomePage']

    main = StreamField([
        #('street', blocks.FragenStrasseBlock()), # blocks.QuestionStreetBlock() blocks.FragenStrasseBlock()
        ('street', blocks.QuestionStreetBlock()),
        #('frage', blocks.FragenItemBlock()),
        #('model', blocks.ModelBlock()),
        #('twoColumns', blocks.TwoColumnBlock())
    ], block_counts={
    'street': {'max_num': 1},
})

    content_panels = Page.content_panels + [
        FieldPanel('main'),
    ]

    # def serve(self, request, *args, **kwargs):
    #     # Update context to include only published posts, ordered by reverse-chron
    #     context = super().get_context(request, *args, **kwargs)
    #
    #     slide = request.GET.get('slide')
    #     if slide is None:
    #         slide = 1
    #     print(slide)
    #     pass

        # last_params = await sync_to_async(get_session)(request)
        # new_params = request.GET.dict()

    #
    #     # if request.method == "POST":
    #     #     form = ThreeTextblocksForm(request.POST, request.FILES)
    #     #     if form.is_valid():
    #     #         samples = form.save(False)
    #     #         samples.user = request.user
    #     #         form.save()
    #     #         if samples is None:
    #     #             #messages.success(request, "Datei wurde erfolgreich hochgeladen.")
    #     #             print('Erfolgreich erstellt')
    #     #         else:
    #     #             #messages.success(request, "Datei wurde erfolgreich aktualisiert.")
    #     #             print('Erfolgreich aktualisiert')
    #     #         obj = ProfilePage.objects.live().last().slug
    #     #         obj = '/' + obj
    #     #         return redirect(obj)
    #     # else:
    #     #     form = ThreeTextblocksForm()
    #     # context['form'] = form
    #
        #return context

# class ForschungsfragenMitTimerPage(Page):
#     parent_page_types = ['home.HomePage']  # 'home.HomePage'
#
#     left = StreamField([
#         ('home', blocks.HomePageBlock()),
#         ('model', blocks.ModelBlock()),
#     ], null=True, max_num=1, use_json_field=True)
#
#     right = StreamField([
#         ('home', blocks.HomePageBlock())
#     ], null=True, max_num=1, use_json_field=True)
#
#
#     content_panels = Page.content_panels + [
#         FieldPanel('left'),
#         FieldPanel('right'),
#     ]