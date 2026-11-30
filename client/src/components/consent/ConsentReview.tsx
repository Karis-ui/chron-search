import React, { useCallback } from 'react';
import { motion } from 'framer-motion';
import {
    FiUser,
    FiMail,
    FiMapPin,
    FiBriefcase,
    FiCheck,
    FiAlertCircle,
    FiShield,
    FiLink,
} from 'react-icons/fi';

import { GlassCard } from '../common/GlassCard';
import { GradientButton } from '../common/GradientButton';
import { GlitchText } from '../common/GlitchText';
import { useConsentStore } from '../../store/consentStore';
import { useConsent } from '../../hooks/useConsent';

interface ConsentReviewProps {
    onNext: () => void;
    onBack: () => void;
}

export const ConsentReview: React.FC<ConsentReviewProps> = ({ onNext, onBack }) => {
    const { wizardData, updateWizardData } = useConsentStore();
    const { grantConsent, isGranting } = useConsent();

    const handleSubmit = useCallback(async () => {
        if (!wizardData.displayName.trim() || !wizardData.acceptTerms) return;
        try {
            await grantConsent({
                display_name: wizardData.displayName.trim(),
                bio: wizardData.bio || '',
                location: wizardData.location || '',
                occupation: wizardData.occupation || '',
                company: wizardData.company || '',
                contact_email: wizardData.contactEmail || '',
                allow_direct_messages: wizardData.allowDirectMessages,
                allow_email_contact: wizardData.allowEmailContact,
                allow_phone_contact: wizardData.allowPhoneContact,
                consent_version: wizardData.consentVersion,
                accept_terms: wizardData.acceptTerms,
            });
            onNext();
        }
        catch {
            return;
        }
    }, [wizardData, grantConsent, onNext]);

    return (
        <div className="space-y-6">
            <div className="text-center mb-6">
                <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    transition={{ type: 'spring', stiffness: 200, damping: 20 }}
                    className="inline-flex items-center justify-center w-16 h-16 mb-4 rounded-2xl bg-gradient-to-br from-cyan-400 to-purple-600 shadow-xl shadow-purple-500/25"
                >
                    <FiCheck className="w-8 h-8 text-white" />
                </motion.div>

                <h2 className="text-2xl sm:text-3xl font-bold text-white mb-2">
                    <GlitchText glitchInterval={5000} intensity={0.4}>
                        Review & Confirm
                    </GlitchText>
                </h2>

                <p className="text-sm text-gray-400 max-w-lg mx-auto">
                    Create your opt-in profile. It will only be included in searches of consenting profiles.
                </p>
            </div>

            <GlassCard variant="dark" padding="lg" className="space-y-4">
                <div className="flex items-center justify-between pb-3 border-b border-white/5">
                    <div className="flex items-center gap-2">
                        <FiUser className="w-4 h-4 text-cyan-400" />
                        <h3 className="text-sm font-semibold text-white">
                            Profile Information
                        </h3>
                    </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <label className="sm:col-span-2">
                        <p className="text-[10px] text-gray-500 font-mono uppercase tracking-wider mb-1">
                            Display Name (required)
                        </p>
                        <input
                            type="text"
                            value={wizardData.displayName}
                            onChange={(event) => updateWizardData({ displayName: event.target.value })}
                            maxLength={255}
                            required
                            className="w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white outline-none focus:border-cyan-400"
                            placeholder="How you want to appear in opt-in search results"
                        />
                    </label>

                    {wizardData.location && (
                        <div>
                            <p className="text-[10px] text-gray-500 font-mono uppercase tracking-wider mb-1">
                                Location
                            </p>
                            <p className="text-sm text-white flex items-center gap-1.5">
                                <FiMapPin className="w-3 h-3 text-gray-500" />
                                {wizardData.location}
                            </p>
                        </div>
                    )}

                    {wizardData.occupation && (
                        <div>
                            <p className="text-[10px] text-gray-500 font-mono uppercase tracking-wider mb-1">
                                Occupation
                            </p>
                            <p className="text-sm text-white flex items-center gap-1.5">
                                <FiBriefcase className="w-3 h-3 text-gray-500" />
                                {wizardData.occupation}
                                {wizardData.company && ` at ${wizardData.company}`}
                            </p>
                        </div>
                    )}

                    {wizardData.bio && (
                        <div className="sm:col-span-2">
                            <p className="text-[10px] text-gray-500 font-mono uppercase tracking-wider mb-1">
                                Bio
                            </p>
                            <p className="text-sm text-gray-300">{wizardData.bio}</p>
                        </div>
                    )}
                </div>
            </GlassCard>

            <GlassCard variant="dark" padding="lg" className="space-y-4">
                <div className="flex items-center gap-2 pb-3 border-b border-white/5">
                    <FiMail className="w-4 h-4 text-green-400" />
                    <h3 className="text-sm font-semibold text-white">
                        Contact Preferences
                    </h3>
                </div>

                <div className="space-y-2">
                    <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-400">Direct Messages</span>
                        <span
                            className={
                                wizardData.allowDirectMessages
                                    ? 'text-green-400 font-mono text-xs'
                                    : 'text-gray-600 font-mono text-xs'
                            }
                        >
                            {wizardData.allowDirectMessages ? '✓ Allowed' : '✗ Disabled'}
                        </span>
                    </div>

                    <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-400">Email Contact</span>
                        <span
                            className={
                                wizardData.allowEmailContact
                                    ? 'text-green-400 font-mono text-xs'
                                    : 'text-gray-600 font-mono text-xs'
                            }
                        >
                            {wizardData.allowEmailContact ? '✓ Allowed' : '✗ Disabled'}
                        </span>
                    </div>

                    <div className="flex items-center justify-between text-sm">
                        <span className="text-gray-400">Phone Contact</span>
                        <span
                            className={
                                wizardData.allowPhoneContact
                                    ? 'text-green-400 font-mono text-xs'
                                    : 'text-gray-600 font-mono text-xs'
                            }
                        >
                            {wizardData.allowPhoneContact ? '✓ Allowed' : '✗ Disabled'}
                        </span>
                    </div>
                </div>
            </GlassCard>

            <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-4 bg-yellow-500/5 border border-yellow-500/20 rounded-xl"
            >
                <div className="flex items-start gap-3">
                    <FiAlertCircle className="w-4 h-4 text-yellow-400 flex-shrink-0 mt-0.5" />
                    <div className="text-xs text-gray-400 leading-relaxed">
                        <p className="font-semibold text-yellow-400 mb-1">
                            Final Confirmation
                        </p>
                        <p>
                            Once confirmed, your profile becomes searchable within seconds. You
                            can revoke at any time from your settings. Revoking removes you from
                            search immediately and deletes all face data.
                        </p>
                    </div>
                </div>
            </motion.div>

            <div className="flex items-center justify-center gap-3 text-[10px] text-gray-500 font-mono">
                <div className="flex items-center gap-1.5">
                    <FiShield className="w-3 h-3 text-green-400" />
                    <span>End-to-end encrypted</span>
                </div>
                <span className="text-gray-700">•</span>
                <div className="flex items-center gap-1.5">
                    <FiLink className="w-3 h-3 text-cyan-400" />
                    <span>GDPR compliant</span>
                </div>
            </div>

            <div className="flex items-center justify-between gap-4 pt-4">
                <button
                    onClick={onBack}
                    className="px-6 py-3 bg-white/5 hover:bg-white/10 rounded-xl border border-white/10 transition-all text-sm text-gray-300 hover:text-white font-mono"
                >
                    ← Back
                </button>

                <GradientButton
                    onClick={handleSubmit}
                    disabled={!wizardData.displayName.trim() || !wizardData.acceptTerms}
                    loading={isGranting}
                    loadingText="Going Live..."
                    variant="rainbow"
                    size="lg"
                    pulse={!isGranting}
                    icon={<FiCheck />}
                    iconPosition="right"
                    className="min-w-[220px]"
                >
                    Confirm & Go Live
                </GradientButton>
            </div>
        </div>
    );
};

export default ConsentReview;