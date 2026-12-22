"""Les opérations métier sur les réservations."""

import logging

from django.db import transaction

from .catalogue import MaterielIntrouvable
from .models import Materiel, Reservation

logger = logging.getLogger(__name__)


class MaterielIndisponible(Exception):
    """Le matériel est hors service ou déjà réservé sur la période."""


def reserver(*, reference, emprunteur, debut, fin, motif):
    """Crée une demande de réservation et la renvoie."""
    with transaction.atomic():
        # Verrouillé jusqu'à la fin de la transaction : une demande simultanée sur le
        # même matériel attend, puis voit la réservation créée ici.
        try:
            materiel = Materiel.objects.select_for_update().get(reference=reference)
        except Materiel.DoesNotExist as erreur:
            raise MaterielIntrouvable(reference) from erreur

        if not Materiel.objects.libres(debut, fin).filter(pk=materiel.pk).exists():
            logger.warning(
                "Réservation refusée : %s indisponible du %s au %s (utilisateur %s)",
                reference,
                debut,
                fin,
                emprunteur.pk,
            )
            raise MaterielIndisponible(reference)

        reservation = Reservation.objects.create(
            materiel=materiel,
            emprunteur=emprunteur,
            debut=debut,
            fin=fin,
            motif=motif,
        )

    logger.info(
        "Réservation %s créée : %s du %s au %s (utilisateur %s)",
        reservation.pk,
        reference,
        debut,
        fin,
        emprunteur.pk,
    )
    return reservation
