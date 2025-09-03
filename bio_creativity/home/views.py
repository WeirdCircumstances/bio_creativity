import csv
import json
import uuid
from collections import defaultdict, Counter
from datetime import datetime
from io import StringIO
from urllib.parse import urlparse

import openpyxl
from io import BytesIO
from bs4 import BeautifulSoup
from django.contrib.admin.views.decorators import staff_member_required
from django.core.serializers.json import DjangoJSONEncoder

from django.http import Http404, HttpResponse
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.utils import timezone
from wagtail.admin import messages
from wagtail.models import Page, Site
from wagtail.images import get_image_model

from home.forms import TextInputForm
from home.models import QAModel, PageModel, UserModel


def next_slide(request):
    context = {}

    ################################
    # get the Wagtail Page
    ################################
    referer = request.META.get('HTTP_REFERER')
    if not referer:
        raise Http404("Kein Referer angegeben")

    path = urlparse(referer).path

    site = Site.find_for_request(request)
    #print(f"site: {site}")
    base_path = site.root_page.url_path
    #print(f"base_path: {base_path}")

    full_url_path = base_path + path.lstrip('/')
    #print(f"full_url_path: {full_url_path}")

    page = Page.objects.live().filter(url_path=full_url_path).first()
    #print(f"live page: {page}")

    if page:
        page = page.specific

    ################################
    # end Wagtail get page
    ################################

    slide = request.GET.get('slide')
    if slide is None or slide == '':
        slide = 0
    slide = int(slide)
    context['slide'] = slide

    _this_slide = page.main._raw_data[0]['value']['pages'][slide]['value'][0]

    _last_slide = page.main._raw_data[0]['value']['pages'][slide - 1]['value'][0]

    # subblock = page.main._raw_data[0]['value']['pages'][slide]

    #print(f">>>>>>>>>>>>>>> {page.main.__dict__}")
    #print(f">>>>>>>>>>>>>>> {page.main._raw_data[0]['value']['pages'][0]['value']}")
    #for entry in page.main._raw_data[0]['value']['pages']:
    #    print(entry['value'])

    #this_slide = list(page.main)[slide]

    #print(f"this_slide (no: {slide}): {this_slide}")

    context['alignment'] = _this_slide['value']['ausrichtung']
    context['title'] = _this_slide['value']['title'] if 'title' in _this_slide['value'] else None
    context['arbeitsanweisung'] = _this_slide['value']['arbeitsanweisung'] if 'arbeitsanweisung' in _this_slide['value'] else None
    context['textfelder'] = _this_slide['value']['textfelder'] if 'textfelder' in _this_slide['value'] else None
    context['convergent'] = _this_slide['value']['convergent'] if 'convergent' in _this_slide['value'] else None
    context['reference_number'] = _this_slide['value']['reference_number'] if 'reference_number' in _this_slide['value'] else None
    context['timer'] = _this_slide['value']['timer'] if ('timer' in _this_slide['value'] and _this_slide['value']['timer'] > 0) else None

    now = timezone.now()
    start_time = now.isoformat(timespec='milliseconds') #.isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    context['start_time'] = start_time

    image_model = get_image_model()
    image_id = _this_slide['value']['image'] if 'image' in _this_slide['value'] else None
    if image_id:
        context['image'] = image_model.objects.get(id=image_id)
        #print(f"Image: {type(context['image'])}")

    if slide < len(page.main._raw_data[0]['value']['pages']) - 1: # stop one before last element
        #print(f"TRUE: {slide} < {len(page.main._raw_data[0]['value']['pages']) -1}")

        _next_slide = page.main._raw_data[0]['value']['pages'][slide + 1]['value'][0]


        #print(f"this slide title: {this_slide['title']}")
        #print(f"next slide title: {next_slide['title']}")

        context['next_alignment'] = _next_slide['value']['ausrichtung']
        context['next_slide_number'] = slide + 1
        context['last_page'] = False
    else:
        #print(f"LAST PAGE - False: {slide} < {len(page.main._raw_data[0]['value']['pages']) -1}")
        context['last_page'] = True

    #print(f"this slide number: {slide}")

    ########################################################
    # work with textfields
    ########################################################

    #print(request.method)

    if request.method == 'POST':
        if 'user_id' not in request.session:
            request.session['user_id'] = str(uuid.uuid4())
            print("Neue User-ID generiert:", request.session['user_id'])
        else:
            print("Vorhandene User-ID:", request.session['user_id'])

        texts = request.POST.getlist('text')
        context['texts'] = texts

        score = sum(1 for text in texts if text.strip())

        is_reference = request.GET.get('is_reference') # GET -> "True"
        reference_number = request.POST.get('reference_number') # the real entry

        print(f"reference_number: {reference_number}")

        start_time = request.GET.get('start_time') # Achtung GET hier!

        passed_time = None
        if start_time:

            start_time = datetime.fromisoformat(start_time.replace(' ', '+'))

            passed_time = timezone.now() - start_time

            #print(f"passed_time={passed_time}")

        user_obj, _ = UserModel.objects.get_or_create(user_id=request.session['user_id'])

        user_obj.session_data = {
            'user_agent': request.META.get('HTTP_USER_AGENT'),
            'ip': request.META.get('REMOTE_ADDR'),
        }
        user_obj.save()

        if is_reference == "True":
            user_obj.reference_number = str(reference_number).lower()
            user_obj.save()

        else:
            page_obj, _ = PageModel.objects.get_or_create(page_title=page.title)

            user_answers, created = QAModel.objects.get_or_create(
                user=user_obj,
                page=page_obj,
                slide_title=_last_slide['value']['title'] if 'title' in _last_slide['value'] else None,
                work_instructions=BeautifulSoup(_last_slide['value']['arbeitsanweisung'] or "", "html.parser").get_text() if 'arbeitsanweisung' in _last_slide['value'] else None,
                answers=texts,
                score=score,
                start_time=start_time,
                stop_time=datetime.fromisoformat(str((timezone.now()).isoformat(timespec='milliseconds').replace(' ', '+'))),
                passed_time=passed_time,
            )

            user_answers.save()

    ########################################################
    # end get textfields
    ########################################################


    last_style = _last_slide['value']['ausrichtung']
    this_style = _this_slide['value']['ausrichtung']
    #next_style = _next_slide['value']['ausrichtung']

    if request.GET.get('first_slide') == 'True':

        #print("################################## first_slide")
        if this_style == 'full_page':
            #print('>>>>>>>>>> First: Load full page')
            return render(request, 'fragments/load_full_page.html', context)
        else:
            #print('>>>>>>>>>>>>> First: Load left right')
            return render(request, 'fragments/load_left_right_page.html', context)

    last_title = context['title'] = _last_slide['value']['title'] if 'title' in _last_slide['value'] else None
    this_title = context['title'] = _this_slide['value']['title'] if 'title' in _this_slide['value'] else None
    #next_title = context['title'] = _next_slide['value']['title'] if 'title' in _next_slide['value'] else None

    #print(f"last_style ({last_title}): {last_style}")
    #print(f"this_style ({this_title}): {this_style}")
    #print(f"next_style ({next_title}): {next_style}")

    if request.GET.get('last_page') == 'True':
        #print("############################# LAST PAGE")
        return HttpResponse(
            '<script>window.location.replace("/");</script>',
            content_type='text/html'
        )

    # ToDo: Wenn auf ein Vollbild Slide eine geteilte Ansicht folgt, dann stimmt die Numerierung der Folien in manchen Fällen nicht mehr
    #  -> es muss zwei mal auf "Weiter" geklickt werden. Wie kann dieser Zustand sicher und einfach erkannt werden?

    #print(f"slide: {slide}, title: {this_title}")
    if (last_style in ('left', 'right') and this_style in ('left', 'right')) or request.GET.get('one_time') == 'True': # gleicher Stil, keine Änderung
        #print(f">>>>>>>>>>>>> normal case, title: {this_title}")
        if _this_slide['type'] == 'model':
            return render(request, 'blocks/model_block.html', context)
        if _this_slide['type'] == 'image':
            return render(request, 'blocks/image_block.html', context)
        else:
            return render(request, 'blocks/single_question_block.html', context)
    elif this_style == 'full_page':
        #print(f'>>>>>>>>>>>>> full page, title: {this_title}')
        return render(request, 'fragments/load_full_page.html', context)
    else:
        #print(f'>>>>>>>>> else case, title: {this_title}')
        return render(request, 'fragments/load_left_right_page.html', context)

# def load_new_style(request):
#     #############################################
#     # kümmert sich nur um den Stil
#     #############################################
#     context = {}
#
#     page, slide, this_slide, subblock, last_slide = get_page_and_current_slide(request)
#
#     context['slide'] = slide
#     context['alignment'] = this_slide['value']['ausrichtung']
#
#     current_style = request.GET.get('current_style')
#     print(f"current_style: {current_style}")
#
#     ################################################
#     # prüfe, wie die nächste Seit aussieht (bisschen dreckig)
#     ################################################
#
#     if slide < len(page.main._raw_data[0]['value']['pages']) - 1: # stop one before last element
#         #print(f"TRUE: {slide} < {len(page.main._raw_data[0]['value']['pages']) -1}")
#         next_slide = page.main._raw_data[0]['value']['pages'][slide + 1]['value'][0]
#         #print(f"this slide title: {this_slide['title']}")
#         #print(f"next slide title: {next_slide['title']}")
#
#         context['next_alignment'] = next_slide['value']['ausrichtung']
#         context['next_slide_number'] = slide + 1
#         context['last_page'] = False
#     else:
#         #print(f"LAST PAGE - False: {slide} < {len(page.main._raw_data[0]['value']['pages']) -1}")
#         context['last_page'] = True
#
#     ################################################
#     # Ende
#     ################################################
#
#     if current_style == 'full_page':
#         print('>>>>>>>>>> Load left right style')
#         return render(request, 'fragments/load_left_right_page.html', context)
#
#     print('>>>>>>>>>> Load full page style')
#     return render(request, 'fragments/load_full_page.html', context)


def add_text_input(request):
    form = TextInputForm()
    html = render_to_string("fragments/text_input_row.html", {"form": form})
    return HttpResponse(html)

def dt_to_str(dt):
    if dt is None:
        return ""
    if hasattr(dt, 'isoformat'):
        s = dt.replace(tzinfo=None).isoformat(timespec='milliseconds') + "+00"
        return s
    return str(dt)

def download_qa_entries(request):

    api = request.GET.get('api')
    format_type = request.GET.get('format')

    all_entries = QAModel.objects.select_related('user', 'page')

    if format_type == "csv":
        # CSV-Modus
        output = StringIO()
        writer = csv.writer(output)

        # Kopfzeile
        writer.writerow([
            "Page Title", "User ID", "Reference Number", "Created At", "Last Seen", "Session Data",
            "Slide Title", "Work Instructions", "Start Time", "Stop Time", "Answers",
        ])

        # Einträge schreiben
        for entry in all_entries:
            writer.writerow([
                entry.page.page_title,
                entry.user.user_id,
                entry.user.reference_number,
                entry.user.created_at,
                entry.user.last_seen,
                json.dumps(entry.user.session_data, ensure_ascii=False),
                entry.slide_title,
                entry.work_instructions,
                entry.start_time,
                entry.stop_time,
                entry.passed_time,
                entry.score,
                json.dumps(entry.answers, ensure_ascii=False),
            ])

        response = HttpResponse(output.getvalue(), content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="qa_entries.csv"'
        return response

    page_counter = Counter()

    pages_dict = defaultdict(lambda: defaultdict(lambda: {
        "user_id": None,
        "reference_number": None,
        "created_at": None,
        "last_seen": None,
        "passed_time_for_test": None,
        "session_data": None,
        "answers": []
    }))

    for entry in all_entries:
        user = entry.user
        page_title = entry.page.page_title
        user_id = str(user.user_id)

        page_counter[entry.slide_title] += 1

        print(page_counter)

        user_data = pages_dict[page_title][user_id]
        user_data["user_id"] = user_id
        user_data["reference_number"] = user.reference_number
        user_data["created_at"] = user.created_at
        user_data["last_seen"] = user.last_seen
        user_data["passed_time_for_test"] = str(user.last_seen - user.created_at)
        user_data["comment"] = None
        user_data["session_data"] = user.session_data

        user_data["answers"].append({
            "slide_title": entry.slide_title,
            "work_instructions": entry.work_instructions,
            "idea_count": entry.score,
            "start_time": entry.start_time,
            "stop_time": entry.stop_time,
            "passed_time": entry.passed_time,
            "answers": entry.answers
        })

        # Prüfe auf doppelte slide_titles
        slide_titles = [a["slide_title"] for a in user_data["answers"]]
        if len(slide_titles) != len(set(slide_titles)):
            print(f"Doppelte slide_titles bei User {user_id} auf Seite '{page_title}'")
            user_data["comment"] = ["Eintrag händisch prüfen"]


    # Sortieren der answers pro Nutzer
    for users in pages_dict.values():
        for user_data in users.values():
            user_data["answers"].sort(key=lambda x: x["start_time"])

    result = []
    for page_title, users in pages_dict.items():
        result.append({
            "page_title": page_title,
            "users": list(users.values())
        })

    response = HttpResponse(
        json.dumps(result, indent=2, ensure_ascii=False, cls=DjangoJSONEncoder),
        content_type='application/json; charset=utf-8'
    )

    if format_type == "xlsx":
        wb = openpyxl.Workbook()
        ws = wb.active

        # Kopfzeile: Die festen Felder zuerst
        fixed_headers = [
            "page_title", "user_id", "reference_number", "created_at", "last_seen", "passed_time_for_test", "comment", "session_data"
        ]

        # Maximale Anzahl an answers über alle User und Seiten finden
        max_answers = 0
        for page_data in result:
            for user_data in page_data["users"]:
                max_answers = max(max_answers, len(user_data["answers"]))

        # Dynamische Header für answers
        answer_keys = ["slide_title", "passed_time", "answers", "idea_count"]
        headers = fixed_headers[:]
        for i in range(1, max_answers + 1):
            for key in answer_keys:
                headers.append(f"answer_{i}_{key}")

        ws.append(headers)

        # Zeilen schreiben - eine Zeile pro User
        for page_data in result:
            page_title = page_data["page_title"]
            for user_data in page_data["users"]:
                row = [
                    page_title,
                    user_data["user_id"],
                    user_data["reference_number"],
                    dt_to_str(user_data["created_at"]) if user_data["created_at"] else "",
                    dt_to_str(user_data["last_seen"]) if user_data["last_seen"] else "",
                    user_data["passed_time_for_test"] if "passed_time_for_test" in user_data else "",
                    user_data["comment"] if "comment" in user_data else "",
                    json.dumps(user_data["session_data"], ensure_ascii=False) if user_data["session_data"] else "",
                ]

                # Answers hinzufügen - alle answers eines Users in eine Zeile
                for i in range(max_answers):
                    if i < len(user_data["answers"]):
                        answer = user_data["answers"][i]
                        row.append(answer.get("slide_title", ""))
                        #row.append(answer.get("work_instructions", ""))
                        #row.append(answer.get("start_time", ""))
                        #row.append(dt_to_str(answer.get("stop_time")))
                        row.append(answer.get("passed_time", ""))
                        row.append(json.dumps(answer.get("answers"), ensure_ascii=False) if answer.get("answers") else "")
                        row.append(answer.get("idea_count", ""))
                    else:
                        # Leere Felder wenn kein answer vorhanden
                        row.extend([""] * len(answer_keys))

                ws.append(row)

        # Excel in Memory schreiben
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="qa_entries_by_user_and_page.xlsx"'
        return response # Excel

    if not api:
        response['Content-Disposition'] = 'attachment; filename="qa_entries_grouped.json"'

    return response # json

@staff_member_required  # Nur für eingeloggte Admin-User
def delete_all_users(request):
    UserModel.objects.all().delete()
    messages.success(request, "Alle User und ihre zugehörigen Antworten wurden gelöscht.")
    return redirect('/')