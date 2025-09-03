from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock


class HomePageBlock(blocks.StructBlock):
    title = blocks.CharBlock(default='Überschrift', help_text="Die Überschrift")
    text_field = blocks.RichTextBlock(required=False, blank=True, null=True, help_text="Das Textfeld", default='',)
    internal_link = blocks.PageChooserBlock(blank=True,
                                            null=True,
                                            required=False,
                                            help_text="Wähle aus, welche Fragen gestellt werden sollen.",
                                            page_type="home.QuestionSequencePage")

    class Meta:
        icon = 'grip'
        template = 'blocks/home_page_block.html'
        label = 'Vorlage für die Homepage'

class ModelBlock(blocks.StructBlock):
    ausrichtung = blocks.ChoiceBlock(
        choices=[
            ('left', 'Links'),
        ],
        icon='cup',
        help_text='Das Modell kann nur links gezeigt werden.'
    )

    class Meta:
            icon = 'grip'
            template = 'blocks/model_block.html'
            label = '3D-Model vom Wolpertinger anzeigen'
            max_num = 1


class ThisImageBlock(blocks.StructBlock):
    image = ImageChooserBlock()
    ausrichtung = blocks.ChoiceBlock(
        choices=[
            ('left', 'Links'),
        ],
        icon='cup',
        help_text='Das Bild kann nur links gezeigt werden.'
    )

    class Meta:
            icon = 'grip'
            template = 'blocks/image_block.html'
            label = 'Ein Bild einfügen.'
            max_num = 1


class FragenItemBlock(blocks.StructBlock):
    title = blocks.CharBlock(blank=True, null=True, help_text='Titel')
    arbeitsanweisung = blocks.RichTextBlock(blank=True, null=True, help_text='Aufgabe formulieren.')
    timer = blocks.IntegerBlock(blank=True, null=True, help_text='Timer, Angabe in Sekunden. 0 Sekunden = kein Timer. ', required=False, default=0)
    textfelder = blocks.BooleanBlock(blank=True, null=True, required=False, help_text='Gibt es in diesem Abschnitt Textfelder, die durch die Teilnehmenden ausgefüllt werden können?')
    convergent = blocks.BooleanBlock(blank=True, default=False, required=False, help_text='Ist das eine Frage zum Konvergenten Denken (= ein großes Textfeld, ohne die Möglichkeit Textfelder hinzuzufügen)?')
    reference_number = blocks.BooleanBlock(null=True,
                                           blank=True,
                                           help_text="Soll hier nach der Referenznummer gefragt werden? (Zur späteren Zuordnung der Testergebnisse zu einem analogen Fragebogen)",
                                           required=False)
    ausrichtung = blocks.ChoiceBlock(
        choices=[
            ('right', 'Rechts'),
            ('full_page', 'Vollbild')
        ],
        icon='cup',
        help_text='Wie soll das Element angezeigt werden?'
    )

    class Meta:
        max_num = 1
        label = 'Eine Seite mit Text.'
        #template = 'blocks/fragen_strasse_block.html'

class FragenStrassePageBlock(blocks.StreamBlock):
    frage = FragenItemBlock()
    model = ModelBlock()
    image = ThisImageBlock()

    class Meta:
        max_num = 1
        label = 'Auswählen, was gezeigt werden soll.'

class QuestionStreetBlock(blocks.StructBlock):
    pages = blocks.ListBlock(FragenStrassePageBlock())

    class Meta:
        icon = 'form'
        template = 'blocks/fragen_strasse_block.html'
        label = 'Pro Page ist nur ein Element möglich!'
        # max_num = 1 # not


class FragenStrasseBlock(blocks.StructBlock):
    pages = blocks.ListBlock(
            blocks.StructBlock([
                ('title', blocks.CharBlock(blank=True, null=True, help_text='Titel')),
                ('arbeitsanweisung', blocks.RichTextBlock(blank=True, null=True, help_text='Aufgabe formulieren.')),
                ('timer', blocks.IntegerBlock(blank=True, null=True, help_text='Timer, Angabe in Sekunden', required=False, default=0)),
                ('textfelder', blocks.BooleanBlock(blank=True, null=True, required=False, help_text='gibt es in diesem Abschnitt Textfelder, die durch die Teilnehmenden ausgefüllt werden können?')),
                ('auswahl', blocks.BooleanBlock(blank=True, null=True, required=False, help_text='Soll in diesem Abschnitt eine Frage ausgewählt werden?')),
                ('seite', blocks.ChoiceBlock(choices=[
                                        ('left', 'Links'),
                                        ('right', 'Rechts'),
                                    ], icon='cup', help_text='Auf welcher Seite soll das Element angezeigt werden?\n Wichtig: Bei der ersten Frage bitte \"Rechts\" auswählen!'))
                ]),
        )
    class Meta:
        icon = 'form'
        template = 'blocks/fragen_strasse_block.html'
        label = 'Eine Auflistung aller Fragen.'


# class GeteiltesLayout(blocks.StructBlock):
#     title = blocks.CharBlock(help_text='Titel')
#     arbeitsanweisung = blocks.RichTextBlock(help_text='Aufgabe formulieren.')
#     timer = blocks.IntegerBlock(help_text='Timer, Angabe in Sekunden')
#     textfelder = blocks.BooleanBlock(required=False, help_text='gibt es in diesem Abschnitt Textfelder, die durch die Teilnehmenden ausgefüllt werden können?')
#     auswahl = blocks.BooleanBlock(required=False, help_text='Soll in diesem Abschnitt eine Frage ausgewählt werden?')
#
#     class Meta:
#         icon = 'form'
#         template = 'blocks/geteiltes_layout_block.html'
#         label = 'Das Layout hat eine linke und rechte Spalte'

class TwoColumnBlock(blocks.StructBlock):
    left_column = blocks.StreamBlock([
        ('text', blocks.RichTextBlock()),
        ('image', ImageChooserBlock()),
    ], icon='arrow-left', label='Linke Spalte')

    right_column = blocks.StreamBlock([
        ('text', blocks.RichTextBlock()),
        ('image', ImageChooserBlock()),
    ], icon='arrow-right', label='Rechte Spalte')

    class Meta:
        template = 'blocks/two_column.html'
        icon = 'placeholder'
        label = 'Zweispaltiger Block'


class ForschungsfrageMitTimerBlock(blocks.StructBlock):
    header = blocks.CharBlock(default='Sie haben 5 Minuten: Notieren Sie möglichst viele Ideen für biologische Forschungsfragen zu diesem besonderen Lebewesen (z.B. Wie groß können Wolpertinger werden).',
                              help_text="Die Überschrift dieser Seite")
    text_field = blocks.RichTextBlock(required=False, blank=True, null=True, help_text="Textfeld", default='',)

    last_site = blocks.BooleanBlock(help_text="Ist das die letzte Seite?", default=False, required=False)
    internal_link = blocks.PageChooserBlock(blank=True, null=True, required=False, help_text="Link auf die nächste Seite")
    next_button = blocks.CharBlock(default='Weiter', help_text="Beschriftung des \"Weiter\"-Knopfs")

    class Meta:
        icon = 'grip'
        template = 'blocks/home_page_block.html'
        label = 'Vorlage für die Homepage'