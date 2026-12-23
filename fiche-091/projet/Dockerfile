# Image de base : version exacte et empreinte
FROM python:3.15.3-slim@sha256:614f36057c9e5cc2\
d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f
# Paquets épinglés, dans une couche à part
COPY requirements.txt /app/
RUN pip install --no-cache-dir \
      -r /app/requirements.txt
# Point de montage, utilisateur sans droits
RUN mkdir /donnees \
 && useradd --uid 10001 --no-create-home analyste
# Le code change souvent : copié en dernier
COPY analyse.py /app/
USER analyste
WORKDIR /app
CMD ["python", "analyse.py"]
