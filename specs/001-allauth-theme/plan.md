# Implementation Plan: Basecoat theme for django-allauth

**Branch**: `001-allauth-theme` | **Date**: 2026-12-31 | **Spec**: [spec.md](./spec.md)

## Summary

A Django app with templates for all elements and layouts of allauth, one built stylesheet for each style, a setting and
system checks.

## Technical Context

**Language/Version**: Python 3.11 to 3.15; CSS. The build with Node.js is for developers only

**Dependencies**: Django 5.2 or later, django-allauth 65.22 or later. Built from the npm package of Basecoat and Simple
Icons. Development: uv, nox, ruff, Playwright, axe

**Testing**: pytest with the test client of Django; Playwright in Chromium, Firefox and WebKit

**Constraints**: no Node.js for users, so the built files are committed; a strict Content Security Policy

## Decisions

| Decision | Reason |
|---|---|
| Elements and layouts, not pages | allauth made them for this. Its pages can change without a change here |
| Markup of Basecoat in the templates | The look is that of the library and no imitation |
| One stylesheet with everything | One request, and nothing to configure |
| No script | Works with every policy. The system decides between light and dark |
| No upper limit for versions | A theme must not keep a project from a security update of allauth |

## Project Structure

```text
src/allauth_basecoat/        the package
frontend/           the build of the stylesheets and logos
example/            a project with every page, in example/states.py
scripts/            pictures, preview, release and the check of the package
tests/              unit, integration, e2e
```
