'use client';

import React from 'react';
import dynamic from 'next/dynamic';
import { UIIcons } from '../ui-icons';

// Cada seção só é baixada quando a pessoa abre: o início do painel carrega mais rápido no celular
const SectionLoading = () => (
  <div className="flex justify-center py-16" aria-busy="true">
    <UIIcons.Loader className="w-6 h-6 animate-spin text-primary" />
  </div>
);
const lazySection = <P,>(load: () => Promise<React.ComponentType<P>>) =>
  dynamic<P>(load, { ssr: false, loading: SectionLoading });

export const CompleteBirthChartSection = lazySection(() => import('../complete-birth-chart-section').then((m) => m.CompleteBirthChartSection));
export const OverviewSection = lazySection(() => import('./overview-section').then((m) => m.OverviewSection));
export const PlanetsSection = lazySection(() => import('./planets-section').then((m) => m.PlanetsSection));
export const HousesSection = lazySection(() => import('./houses-section').then((m) => m.HousesSection));
export const Guide2026Section = lazySection(() => import('./guide-2026-section').then((m) => m.Guide2026Section));
export const AspectsSection = lazySection(() => import('./aspects-section').then((m) => m.AspectsSection));
export const LunarNodesSection = lazySection(() => import('./lunar-nodes-section').then((m) => m.LunarNodesSection));
export const BiorhythmsSection = lazySection(() => import('./biorhythms-section').then((m) => m.BiorhythmsSection));
export const SynastrySection = lazySection(() => import('./synastry-section').then((m) => m.SynastrySection));
export const ChatSection = lazySection(() => import('./chat-section').then((m) => m.ChatSection));
export const SubscriptionSection = lazySection(() => import('./subscription-section').then((m) => m.SubscriptionSection));
export const SolarReturnSection = lazySection(() => import('../solar-return-section').then((m) => m.SolarReturnSection));
export const NumerologySection = lazySection(() => import('../numerology-section').then((m) => m.NumerologySection));
export const AdminBlogSection = lazySection(() => import('../admin/admin-blog-section').then((m) => m.AdminBlogSection));
export const AdminUsersSection = lazySection(() => import('../admin/admin-users-section').then((m) => m.AdminUsersSection));
