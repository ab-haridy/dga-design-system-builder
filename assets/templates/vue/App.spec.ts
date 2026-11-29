import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import App from '../App.vue'

describe('App', () => {
  it('renders the site name in the hero', () => {
    const wrapper = mount(App)
    expect(wrapper.find('h1').text()).toContain('{{site_name}}')
  })

  it('toggles the mobile menu and closes it with Escape', async () => {
    const wrapper = mount(App, { attachTo: document.body })
    const toggle = wrapper.find('.dga-header__toggle')
    await toggle.trigger('click')
    expect(toggle.attributes('aria-expanded')).toBe('true')
    expect(wrapper.find('.dga-header').classes()).toContain('is-open')
    await wrapper.find('.dga-header').trigger('keydown', { key: 'Escape' })
    expect(toggle.attributes('aria-expanded')).toBe('false')
    expect(document.activeElement).toBe(toggle.element)
    wrapper.unmount()
  })
})
