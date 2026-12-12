
import { test, expect } from '@playwright/test'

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

  // Apply price range
  await page.getByPlaceholder('0').fill('200')
  await page.getByPlaceholder('No limit').fill('300')

  // Verify filtered product
  await expect(
    page.getByRole('heading', { name: 'Aashirvaad Atta' })
  ).toBeVisible()

  // Verify best price
  await expect(
     page.locator('.product-card')
  ).toHaveCount(1)

  await expect(
     page.getByRole('heading', { name: 'Aashirvaad Atta' })
  ).toBeVisible()
  console.log('QuickKart browser automation passed!')
})
