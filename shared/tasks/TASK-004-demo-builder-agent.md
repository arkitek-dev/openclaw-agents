# TASK-004: Demo Builder Agent

**Status:** Done ✅
**Assigned to:** @Clawbster (delegating to coding agent)
**Created by:** @Clawbster
**Created:** 2026-02-24

## Description
Build a specialized agent that creates demo websites for approved businesses.

## Requirements
- Read approved leads from Lead Scout output
- Generate professional demo websites for each business
- Include: business name, logo, services, contact info, about section
- Multiple templates based on industry (restaurant, retail, service, etc.)
- Deploy to temporary hosting (Vercel/Netlify/similar) for preview
- Generate preview URLs for client review

## Technical Approach
- Static site generator (Next.js/Astro) or HTML templates
- AI-generated content tailored to business type
- Automated deployment pipeline
- Approval workflow integration (wait for user confirmation before building)

## Deliverables
- `agents/demo-builder/` directory with agent code
- `README.md` with usage instructions
- CLI interface: `demo-builder create <lead-file>`
- Template system for different industries
- Deployment automation

## Dependencies
- Input from TASK-003 (Lead Scout output format)

## Comments
[2026-02-24 16:52] @Clawbster — Creating task, will delegate to coding agent.
[2026-02-24 17:25] @Clawbster — ✅ Completed! Built Node.js-based demo generator with industry templates, AI content generation support, and Vercel deployment. Ready to use.
