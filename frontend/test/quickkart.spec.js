
const { test, expect } = require('@playwright/test')

test('QuickKart price comparison workflow', async ({ page }) => {

  // Open QuickKart
  await page.goto('http://localhost:5173/')

  // Verify homepage
  await expect(
    page.getByText('Find the Best Grocery Deals')
  ).toBeVisible()

  // Search for Amul
  const searchBox = page.getByPlaceholder(
    'Search milk, rice, oil, noodles...'
  )

  await searchBox.fill('Amul')

  await expect(
    page.getByRole('heading', { name: 'Amul Taaza Milk' })
  ).toBeVisible()

  // Clear search
  await searchBox.fill('')

  // Apply minimum price
  await page.getByPlaceholder('0').fill('200')

  // Apply maximum price
  await page.getByPlaceholder('No limit').fill('300')

  // Verify Aashirvaad Atta
  await expect(
    page.getByRole('heading', { name: 'Aashirvaad Atta' })
  ).toBeVisible()

  // Verify lowest price
  await expect(
    page.getByText('₹259.00')
  ).toBeVisible()

  console.log('QuickKart browser automation passed!')

})
