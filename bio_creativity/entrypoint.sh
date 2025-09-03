#!/bin/bash

# set -e ' end this script when a error occurs'

if [ "$DATABASE" = "postgres" ]
then
    echo "Waiting for postgres..."

    while ! nc -z $POSTGRES_HOST $POSTGRES_PORT; do
      sleep 0.1
    done

    echo "PostgreSQL started"
fi

if [ "$DEBUG" = "True" ]
then
  python manage.py makemigrations
  python manage.py migrate

  #django-admin makemessages -l de
  #django-admin makemessages -l en
  #django-admin makemessages -l es

  #crontab /app/cron
else
  cd /app/bio_creativity/static
  npm install
  cd /app

  python manage.py migrate --settings=bio_creativity.settings.production
  python manage.py collectstatic --settings=bio_creativity.settings.production --no-input --clear # also required by wagtail_localize
  python manage.py compress --settings=bio_creativity.settings.production --force # SCSS
  python manage.py update_index --settings=bio_creativity.settings.production
  python manage.py check --deploy
fi

# set timezone also in TIME_ZONE in settings for system wide settings (just to be sure)
rm -rf /etc/localtime
ln -s /usr/share/zoneinfo/Europe/Berlin /etc/localtime

#crontab /app/cron
#service cron enable
#service cron start
#printenv > /etc/environment # need to export all env to this file to access them from crontab

exec "$@"
