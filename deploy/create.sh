#!/usr/bin/env bash
# Run in Google Cloud Shell. Creates a static IP, firewall rule and the VM that runs deploy/setup.sh at boot.
set -uo pipefail
PROJECT=${PROJECT:-gen-lang-client-0719069580}
REGION=europe-west2; ZONE=europe-west2-b
SETUP_URL="https://raw.githubusercontent.com/defisensei-maxxing/telegraph-coa-evaluator/4d2010d8c132a307cf4b0cf2d14af5ec75db7a01/deploy/setup.sh"
gcloud config set project "$PROJECT" -q
gcloud services enable compute.googleapis.com -q
gcloud compute addresses describe coa-ip --region=$REGION >/dev/null 2>&1 || gcloud compute addresses create coa-ip --region=$REGION -q
gcloud compute firewall-rules describe allow-web-coa >/dev/null 2>&1 || gcloud compute firewall-rules create allow-web-coa --allow=tcp:80,tcp:443 --target-tags=https-server -q
gcloud compute instances describe coa-eval --zone=$ZONE >/dev/null 2>&1 || gcloud compute instances create coa-eval \
  --zone=$ZONE --machine-type=e2-standard-4 \
  --image-family=ubuntu-2404-lts-amd64 --image-project=ubuntu-os-cloud \
  --boot-disk-size=40GB --address=coa-ip --tags=https-server \
  --metadata=startup-script="curl -fsSL $SETUP_URL | bash" -q
IP=$(gcloud compute addresses describe coa-ip --region=$REGION --format='value(address)')
echo "COA_RUNNABLE_URL=https://$(echo $IP | tr . -).sslip.io/runnable"
