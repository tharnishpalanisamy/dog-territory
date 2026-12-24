import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import (
    AIServiceBadResponseException,
    AIServiceTimeoutException,
    AIServiceUnavailableException,
    AssignmentAlreadyClaimedException,
    AssignmentNotFoundException,
    AssignmentUpdateNotFoundException,
    ClinicInUseException,
    ClinicNotFoundException,
    DogNotFoundException,
    EmailAlreadyExists,
    InvalidCredentialsException,
    InvalidRefreshTokenException,
    NotAuthorizedException,
    ReportNotFoundException,
    UserNotFoundException,
    VolunteerAlreadyExistsException,
    VolunteerNotApprovedException,
    VolunteerNotFoundException,
    VolunteerServiceNotAvailable,
)

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(UserNotFoundException)
    async def user_not_found_handler(
        request: Request,
        exc: UserNotFoundException,
    ) -> JSONResponse:
        logger.info("User not found")

        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "User not found"},
        )

    @app.exception_handler(DogNotFoundException)
    async def dog_not_found_handler(
        request: Request,
        exc: DogNotFoundException,
    ) -> JSONResponse:
        logger.info("Dog not found")

        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "Dog not found"},
        )

    @app.exception_handler(ReportNotFoundException)
    async def report_not_found_handler(
        request: Request,
        exc: ReportNotFoundException,
    ) -> JSONResponse:
        logger.info("Report not found")
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "Report not found"},
        )

    @app.exception_handler(AssignmentNotFoundException)
    async def assignment_not_found_handler(
        request: Request,
        exc: AssignmentNotFoundException,
    ) -> JSONResponse:
        logger.info("Assignment not found")
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "Assignment not found"},
        )

    @app.exception_handler(AssignmentUpdateNotFoundException)
    async def assignment_update_not_found_handler(
        request: Request,
        exc: AssignmentUpdateNotFoundException,
    ) -> JSONResponse:
        logger.info("Assignment update not found")
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "Assignment update not found"},
        )

    @app.exception_handler(ClinicNotFoundException)
    async def clinic_not_found_handler(
        request: Request,
        exc: ClinicNotFoundException,
    ) -> JSONResponse:
        logger.info("Clinic not found")
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "Clinic not found"},
        )

    @app.exception_handler(ClinicInUseException)
    async def clinic_in_use_handler(
        request: Request,
        exc: ClinicInUseException,
    ) -> JSONResponse:
        logger.info("Clinic is still referenced")
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc) or "Clinic is still in use"},
        )

    @app.exception_handler(AssignmentAlreadyClaimedException)
    async def assignment_already_claimed_handler(
        request: Request,
        exc: AssignmentAlreadyClaimedException,
    ) -> JSONResponse:
        logger.info("Assignment is already assigned")
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc) or "Assignment has already been assigned"},
        )

    @app.exception_handler(VolunteerNotFoundException)
    async def volunteer_not_found_handler(
        request: Request,
        exc: VolunteerNotFoundException,
    ) -> JSONResponse:
        logger.info("Volunteer not found")
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc) or "Volunteer not found"},
        )

    @app.exception_handler(VolunteerNotApprovedException)
    async def volunteer_not_approved_handler(
        request: Request,
        exc: VolunteerNotApprovedException,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=403,
            content={"detail": str(exc) or "Volunteer approval is required"},
        )

    @app.exception_handler(VolunteerServiceNotAvailable)
    async def volunteer_service_not_available_handler(
        request: Request,
        exc: VolunteerServiceNotAvailable,
    ) -> JSONResponse:
        logger.info("Volunteer does not serve the requested location")
        return JSONResponse(
            status_code=422,
            content={"detail": str(exc) or "Volunteer does not serve that location"},
        )

    @app.exception_handler(VolunteerAlreadyExistsException)
    async def volunteer_already_exists_handler(
        request: Request,
        exc: VolunteerAlreadyExistsException,
    ) -> JSONResponse:
        logger.info("Volunteer already exists")
        return JSONResponse(
            status_code=409,
            content={"detail": str(exc) or "Volunteer already exists"},
        )

    @app.exception_handler(EmailAlreadyExists)
    async def email_already_exists_handler(
        request: Request,
        exc: EmailAlreadyExists,
    ) -> JSONResponse:
        logger.info("Registration failed: email already exists")

        return JSONResponse(
            status_code=409,
            content={"detail": str(exc) or "Email already exists"},
        )

    @app.exception_handler(InvalidCredentialsException)
    async def invalid_credentials_handler(
        request: Request,
        exc: InvalidCredentialsException,
    ) -> JSONResponse:
        logger.warning("Authentication failed: invalid credentials")

        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid email or password"},
        )

    @app.exception_handler(InvalidRefreshTokenException)
    async def invalid_refresh_token_handler(
        request: Request,
        exc: InvalidRefreshTokenException,
    ) -> JSONResponse:
        logger.warning("Refresh token validation failed")

        return JSONResponse(
            status_code=401,
            content={"detail": str(exc) or "Invalid or expired refresh token"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(NotAuthorizedException)
    async def not_authorized_handler(
        request: Request,
        exc: NotAuthorizedException,
    ) -> JSONResponse:
        logger.warning("Authorization failed")

        return JSONResponse(
            status_code=403,
            content={
                "detail": str(exc) or "You are not authorized to perform this action"
            },
        )

    @app.exception_handler(AIServiceUnavailableException)
    async def ai_service_unavailable_handler(
        request: Request,
        exc: AIServiceUnavailableException,
    ) -> JSONResponse:
        logger.error("AI service is unavailable")

        return JSONResponse(
            status_code=503,
            content={"detail": "AI service is temporarily unavailable"},
        )

    @app.exception_handler(AIServiceTimeoutException)
    async def ai_service_timeout_handler(
        request: Request,
        exc: AIServiceTimeoutException,
    ) -> JSONResponse:
        logger.error("AI service request timed out")

        return JSONResponse(
            status_code=504,
            content={"detail": "AI service request timed out"},
        )

    @app.exception_handler(AIServiceBadResponseException)
    async def ai_service_bad_response_handler(
        request: Request,
        exc: AIServiceBadResponseException,
    ) -> JSONResponse:
        logger.error("AI service returned an invalid response")

        return JSONResponse(
            status_code=502,
            content={"detail": "Invalid response received from AI service"},
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.error(
            "Unhandled error while processing %s %s",
            request.method,
            request.url.path,
            exc_info=(type(exc), exc, exc.__traceback__),
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "An internal server error occurred"},
        )
