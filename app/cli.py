import argparse
import json
import os
from typing import Iterable

from app.orchestrator.pipeline import run_pipeline
from app.utils.linkedin_urls import parse_urls


def _split_csv(value: str) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def _load_cookies_from_json(path: str) -> dict[str, str]:
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("cookies JSON must be an object with key/value pairs")
    return {str(k): str(v) for k, v in data.items()}


def _load_cookies_from_env() -> dict[str, str]:
    cookies = {}
    li_at = os.getenv("LI_AT")
    jsessionid = os.getenv("JSESSIONID")
    if li_at:
        cookies["li_at"] = li_at
    if jsessionid:
        cookies["JSESSIONID"] = jsessionid
    return cookies


def _parse_cookie_kv(values: Iterable[str]) -> dict[str, str]:
    cookies: dict[str, str] = {}
    for item in values:
        if "=" not in item:
            raise ValueError(f"Invalid cookie format: {item}. Use key=value")
        key, value = item.split("=", 1)
        cookies[key.strip()] = value.strip()
    return cookies


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LinkedIn scraping pipeline")
    parser.add_argument(
        "--usernames",
        default="",
        help="Lista de usernames separados por vírgula (ex: johndoe,janedoe)",
    )
    parser.add_argument(
        "--companies",
        default="",
        help="Lista de company slugs separados por vírgula (ex: google,microsoft)",
    )
    parser.add_argument(
        "--cookies-json",
        default="",
        help="Caminho para arquivo JSON com cookies (ex: {\"li_at\": \"...\"})",
    )
    parser.add_argument(
        "--cookie",
        action="append",
        default=[],
        help="Cookie no formato key=value (pode repetir).",
    )
    parser.add_argument(
        "--urls-file",
        default="",
        help="Arquivo .txt com URLs do LinkedIn (uma por linha).",
    )
    parser.add_argument(
        "--send-invites",
        action="store_true",
        help="Enviar convites de conexão para os usernames informados.",
    )
    parser.add_argument(
        "--invite-message",
        default="",
        help="Mensagem opcional para convite (nota).",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    usernames = _split_csv(args.usernames)
    company_slugs = _split_csv(args.companies)
    if args.urls_file:
        with open(args.urls_file, "r", encoding="utf-8") as handle:
            urls = [line.strip() for line in handle.readlines() if line.strip()]
        file_usernames, file_companies = parse_urls(urls)
        usernames.extend(file_usernames)
        company_slugs.extend(file_companies)

    cookies: dict[str, str] = {}
    if args.cookies_json:
        cookies.update(_load_cookies_from_json(args.cookies_json))

    if args.cookie:
        cookies.update(_parse_cookie_kv(args.cookie))

    if not cookies:
        cookies.update(_load_cookies_from_env())

    if not cookies:
        raise SystemExit(
            "Nenhum cookie encontrado. Use --cookies-json, --cookie ou defina LI_AT/JSESSIONID."
        )

    if not usernames and not company_slugs:
        raise SystemExit("Informe --usernames e/ou --companies, ou --urls-file.")

    invite_message = args.invite_message.strip() or None
    run_pipeline(
        usernames,
        company_slugs,
        cookies,
        send_invites=args.send_invites,
        invite_message=invite_message,
    )


if __name__ == "__main__":
    main()
