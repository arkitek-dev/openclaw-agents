# Demo Builder - Website Generator for Local Businesses

Create professional demo websites for businesses identified by Lead Scout.

## Features

- 🎨 Industry-specific templates (Restaurant, Retail, Services, Professional)
- 🤖 AI-powered content generation
- 🚀 One-command deployment to Vercel
- 📱 Mobile-responsive designs
- ⚡ Fast static sites with Astro

## Installation

```bash
cd agents/demo-builder
npm install
```

Create `.env` file:

```
OPENAI_API_KEY=your_openai_key
VERCEL_TOKEN=your_vercel_token  # Optional, for deployment
```

## Usage

### Create Single Demo

```bash
npm run create -- --lead-file ../lead-scout/leads.json --business "ABC Plumbing"
```

### Batch Create (Interactive Approval)

```bash
npm run batch -- --lead-file ../lead-scout/leads.json
```

You'll be prompted to approve each business before creating its demo site.

### Deploy to Vercel

```bash
npm run deploy -- --demo demos/abc-plumbing
```

## Templates

- **restaurant** - Food & dining businesses
- **retail** - Shops & stores
- **services** - Plumbing, HVAC, contractors
- **professional** - Lawyers, accountants, consultants

Templates are auto-selected based on business category from Lead Scout data.

## Output Structure

```
demos/
├── abc-plumbing/
│   ├── index.html
│   ├── about.html
│   ├── services.html
│   ├── contact.html
│   └── assets/
│       ├── styles.css
│       └── images/
└── xyz-restaurant/
    └── ...
```

## Workflow

1. **Lead Scout** finds businesses → `leads.json`
2. **Review** leads.json, note which businesses to target
3. **Demo Builder** creates sites → `demos/` folder
4. **Deploy** to Vercel → Get preview URLs
5. **Reach out** to businesses with their demo site

## AI Content Generation

The builder uses OpenAI to generate:
- Business descriptions
- Service/menu descriptions
- About section content
- SEO meta descriptions

All content is tailored to the business name, category, and location.

## Customization

Edit templates in `templates/` directory:
- `templates/restaurant/`
- `templates/retail/`
- `templates/services/`
- `templates/professional/`

## Next Steps

After creating demos:
1. Review the generated sites locally
2. Deploy approved sites to Vercel
3. Send preview URLs to prospects
4. Close deals! 💰
