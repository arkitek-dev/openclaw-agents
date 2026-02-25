#!/usr/bin/env node
import fs from 'fs-extra';
import path from 'path';
import { fileURLToPath } from 'url';
import chalk from 'chalk';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

async function createDemo(leadFile, businessName) {
  console.log(chalk.blue('🏗️  Demo Builder Starting...'));
  
  // Read leads file
  const leads = JSON.parse(await fs.readFile(leadFile, 'utf-8'));
  
  // Find business
  const business = leads.leads.find(l => l.name === businessName);
  if (!business) {
    console.error(chalk.red(`❌ Business "${businessName}" not found in leads file`));
    process.exit(1);
  }
  
  console.log(chalk.green(`✅ Found: ${business.name}`));
  console.log(chalk.gray(`   Category: ${business.category}`));
  console.log(chalk.gray(`   Rating: ${business.rating} (${business.review_count} reviews)`));
  
  // Determine template based on category
  const template = selectTemplate(business.category);
  console.log(chalk.blue(`📋 Using template: ${template}`));
  
  // Create demo directory
  const demoDir = path.join(process.cwd(), 'demos', slugify(business.name));
  await fs.ensureDir(demoDir);
  
  // Generate content
  console.log(chalk.blue('✨ Generating AI content...'));
  const content = await generateContent(business);
  
  // Build site from template
  console.log(chalk.blue('🔨 Building demo site...'));
  await buildSite(demoDir, template, business, content);
  
  console.log(chalk.green(`\n✅ Demo created: ${demoDir}`));
  console.log(chalk.gray(`\nNext steps:`));
  console.log(chalk.gray(`  1. Review: open ${demoDir}/index.html`));
  console.log(chalk.gray(`  2. Deploy: npm run deploy -- --demo ${demoDir}`));
}

function selectTemplate(category) {
  const cat = category.toLowerCase();
  if (cat.includes('restaurant') || cat.includes('cafe') || cat.includes('food')) {
    return 'restaurant';
  }
  if (cat.includes('shop') || cat.includes('store') || cat.includes('retail')) {
    return 'retail';
  }
  if (cat.includes('lawyer') || cat.includes('accountant') || cat.includes('consult')) {
    return 'professional';
  }
  return 'services';  // Default for plumbers, electricians, etc.
}

async function generateContent(business) {
  // TODO: Integrate OpenAI for content generation
  // For now, return placeholder content
  return {
    tagline: `Professional ${business.category} Services`,
    description: `${business.name} is a trusted ${business.category.toLowerCase()} serving the local community. With a ${business.rating}-star rating and ${business.review_count} reviews, we're committed to excellence.`,
    services: [
      'Quality Service',
      'Experienced Professionals',
      'Customer Satisfaction Guaranteed'
    ],
    about: `Located at ${business.address}, ${business.name} has been serving the community with pride. Contact us at ${business.phone} to learn more.`
  };
}

async function buildSite(demoDir, template, business, content) {
  // Create basic HTML structure
  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${business.name} - ${content.tagline}</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; line-height: 1.6; color: #333; }
    header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 4rem 2rem; text-align: center; }
    h1 { font-size: 2.5rem; margin-bottom: 0.5rem; }
    .tagline { font-size: 1.25rem; opacity: 0.9; }
    .container { max-width: 1200px; margin: 0 auto; padding: 2rem; }
    .rating { font-size: 1.5rem; margin: 1rem 0; }
    .star { color: #fbbf24; }
    section { margin: 3rem 0; }
    h2 { color: #667eea; margin-bottom: 1rem; font-size: 2rem; }
    .services { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 2rem; margin: 2rem 0; }
    .service-card { background: #f8f9fa; padding: 2rem; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
    .cta { background: #667eea; color: white; padding: 1rem 2rem; border: none; border-radius: 8px; font-size: 1.1rem; cursor: pointer; margin-top: 1rem; }
    .cta:hover { background: #5568d3; }
    .contact { background: #f8f9fa; padding: 2rem; border-radius: 8px; margin-top: 2rem; }
    footer { background: #2d3748; color: white; text-align: center; padding: 2rem; margin-top: 4rem; }
  </style>
</head>
<body>
  <header>
    <h1>${business.name}</h1>
    <p class="tagline">${content.tagline}</p>
    <div class="rating">
      ${'<span class="star">★</span>'.repeat(Math.floor(business.rating))}
      ${business.rating} (${business.review_count} reviews)
    </div>
  </header>

  <div class="container">
    <section id="about">
      <h2>About Us</h2>
      <p>${content.description}</p>
      <p style="margin-top: 1rem;">${content.about}</p>
    </section>

    <section id="services">
      <h2>Our Services</h2>
      <div class="services">
        ${content.services.map(service => `
          <div class="service-card">
            <h3>${service}</h3>
            <p>We provide top-quality ${service.toLowerCase()} for all your needs.</p>
          </div>
        `).join('')}
      </div>
    </section>

    <section id="contact" class="contact">
      <h2>Get In Touch</h2>
      <p><strong>Address:</strong> ${business.address}</p>
      <p><strong>Phone:</strong> ${business.phone}</p>
      <button class="cta" onclick="alert('Call us at ${business.phone}')">Contact Us Today</button>
    </section>
  </div>

  <footer>
    <p>&copy; 2026 ${business.name}. All rights reserved.</p>
    <p style="opacity: 0.7; margin-top: 0.5rem;">Demo site created with Demo Builder</p>
  </footer>
</body>
</html>`;

  await fs.writeFile(path.join(demoDir, 'index.html'), html);
}

function slugify(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

// Parse CLI args
const args = process.argv.slice(2);
const leadFileIndex = args.indexOf('--lead-file');
const businessIndex = args.indexOf('--business');

if (leadFileIndex === -1 || businessIndex === -1) {
  console.error(chalk.red('Usage: npm run create -- --lead-file <path> --business "<Business Name>"'));
  process.exit(1);
}

const leadFile = args[leadFileIndex + 1];
const businessName = args[businessIndex + 1];

createDemo(leadFile, businessName).catch(console.error);
