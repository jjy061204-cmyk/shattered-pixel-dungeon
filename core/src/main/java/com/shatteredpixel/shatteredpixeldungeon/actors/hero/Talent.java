/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.GamesInProgress;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArtifactRecharge;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CounterBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.EnhancedRings;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LostInventory;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.PhysicalEmpower;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Recharging;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RevealedArea;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ScrollEmpower;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.TargetActTriggerBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.WandEmpower;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.Ratmogrify;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.DivineSense;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.RecallInscription;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.SpellSprite;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClothArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HolyTome;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HornOfPlenty;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.Ring;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfRecharging;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfUpgrade;
import com.shatteredpixel.shatteredpixeldungeon.items.stones.Runestone;
import com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfIntuition;
import com.shatteredpixel.shatteredpixeldungeon.items.trinkets.ShardOfOblivion;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Gloves;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.GameMath;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;

public enum Talent {

	/***********************
	 * (we re-use the variable for this declared in Badges.java)
	 * Talents added with icon IDs beyond CUSTOM_THRESHOLD use Assets.Custom.TALENT_ICONS_CUSTOM,
	 * instead of Assets.Interface.TALENT_ICONS. This makes it easier for other devs to add new talents
	 * to Shattered without having to mess with the base talent icons file, and manage upstream changes
	 *
	 * Note that the order of talents in the enum below doesn't need to relate to their sprite ID
	 ***********************/

	//Warrior T1
	HEARTY_MEAL(0), VETERANS_INTUITION(1), PROVOKED_ANGER(2), IRON_WILL(3),
	//Warrior T2
	IRON_STOMACH(4), LIQUID_WILLPOWER(5), RUNIC_TRANSFERENCE(6), LETHAL_MOMENTUM(7), IMPROVISED_PROJECTILES(8),
	//Warrior T3
	HOLD_FAST(9, 3), STRONGMAN(10, 3),
	//Berserker T3
	ENDLESS_RAGE(11, 3), DEATHLESS_FURY(12, 3), ENRAGED_CATALYST(13, 3),
	//Gladiator T3
	CLEAVE(14, 3), LETHAL_DEFENSE(15, 3), ENHANCED_COMBO(16, 3),
	//Heroic Leap T4
	BODY_SLAM(17, 4), IMPACT_WAVE(18, 4), DOUBLE_JUMP(19, 4),
	//Shockwave T4
	EXPANDING_WAVE(20, 4), STRIKING_WAVE(21, 4), SHOCK_FORCE(22, 4),
	//Endure T4
	SUSTAINED_RETRIBUTION(23, 4), SHRUG_IT_OFF(24, 4), EVEN_THE_ODDS(25, 4),

	//Mage T1
	EMPOWERING_MEAL(32), SCHOLARS_INTUITION(33), LINGERING_MAGIC(34), BACKUP_BARRIER(35),
	//Mage T2
	ENERGIZING_MEAL(36), INSCRIBED_POWER(37), WAND_PRESERVATION(38), ARCANE_VISION(39), SHIELD_BATTERY(40),
	//Mage T3
	DESPERATE_POWER(41, 3), ALLY_WARP(42, 3),
	//Battlemage T3
	EMPOWERED_STRIKE(43, 3), MYSTICAL_CHARGE(44, 3), EXCESS_CHARGE(45, 3),
	//Warlock T3
	SOUL_EATER(46, 3), SOUL_SIPHON(47, 3), NECROMANCERS_MINIONS(48, 3),
	//Elemental Blast T4
	BLAST_RADIUS(49, 4), ELEMENTAL_POWER(50, 4), REACTIVE_BARRIER(51, 4),
	//Wild Magic T4
	WILD_POWER(52, 4), FIRE_EVERYTHING(53, 4), CONSERVED_MAGIC(54, 4),
	//Warp Beacon T4
	TELEFRAG(55, 4), REMOTE_BEACON(56, 4), LONGRANGE_WARP(57, 4),

	//Rogue T1
	CACHED_RATIONS(64), THIEFS_INTUITION(65), SUCKER_PUNCH(66), PROTECTIVE_SHADOWS(67),
	//Rogue T2
	MYSTICAL_MEAL(68), INSCRIBED_STEALTH(69), WIDE_SEARCH(70), SILENT_STEPS(71), ROGUES_FORESIGHT(72),
	//Rogue T3
	ENHANCED_RINGS(73, 3), LIGHT_CLOAK(74, 3),
	//Assassin T3
	ENHANCED_LETHALITY(75, 3), ASSASSINS_REACH(76, 3), BOUNTY_HUNTER(77, 3),
	//Freerunner T3
	EVASIVE_ARMOR(78, 3), PROJECTILE_MOMENTUM(79, 3), SPEEDY_STEALTH(80, 3),
	//Smoke Bomb T4
	HASTY_RETREAT(81, 4), BODY_REPLACEMENT(82, 4), SHADOW_STEP(83, 4),
	//Death Mark T4
	FEAR_THE_REAPER(84, 4), DEATHLY_DURABILITY(85, 4), DOUBLE_MARK(86, 4),
	//Shadow Clone T4
	SHADOW_BLADE(87, 4), CLONED_ARMOR(88, 4), PERFECT_COPY(89, 4),

	//Huntress T1
	NATURES_BOUNTY(96), SURVIVALISTS_INTUITION(97), FOLLOWUP_STRIKE(98), NATURES_AID(99),
	//Huntress T2
	INVIGORATING_MEAL(100), LIQUID_NATURE(101), REJUVENATING_STEPS(102), HEIGHTENED_SENSES(103), DURABLE_PROJECTILES(104),
	//Huntress T3
	POINT_BLANK(105, 3), SEER_SHOT(106, 3),
	//Sniper T3
	FARSIGHT(107, 3), SHARED_ENCHANTMENT(108, 3), SHARED_UPGRADES(109, 3),
	//Warden T3
	DURABLE_TIPS(110, 3), BARKSKIN(111, 3), SHIELDING_DEW(112, 3),
	//Spectral Blades T4
	FAN_OF_BLADES(113, 4), PROJECTING_BLADES(114, 4), SPIRIT_BLADES(115, 4),
	//Natures Power T4
	GROWING_POWER(116, 4), NATURES_WRATH(117, 4), WILD_MOMENTUM(118, 4),
	//Spirit Hawk T4
	EAGLE_EYE(119, 4), GO_FOR_THE_EYES(120, 4), SWIFT_SPIRIT(121, 4),

	//Duelist T1
	STRENGTHENING_MEAL(128), ADVENTURERS_INTUITION(129), PATIENT_STRIKE(130), AGGRESSIVE_BARRIER(131),
	//Duelist T2
	FOCUSED_MEAL(132), LIQUID_AGILITY(133), WEAPON_RECHARGING(134), LETHAL_HASTE(135), SWIFT_EQUIP(136),
	//Duelist T3
	PRECISE_ASSAULT(137, 3), DEADLY_FOLLOWUP(138, 3),
	//Champion T3
	VARIED_CHARGE(139, 3), TWIN_UPGRADES(140, 3), COMBINED_LETHALITY(141, 3),
	//Monk T3
	UNENCUMBERED_SPIRIT(142, 3), MONASTIC_VIGOR(143, 3), COMBINED_ENERGY(144, 3),
	//Challenge T4
	CLOSE_THE_GAP(145, 4), INVIGORATING_VICTORY(146, 4), ELIMINATION_MATCH(147, 4),
	//Elemental Strike T4
	ELEMENTAL_REACH(148, 4), STRIKING_FORCE(149, 4), DIRECTED_POWER(150, 4),
	//Feint T4
	FEIGNED_RETREAT(151, 4), EXPOSE_WEAKNESS(152, 4), COUNTER_ABILITY(153, 4),

	//Cleric T1
	SATIATED_SPELLS(160), HOLY_INTUITION(161), SEARING_LIGHT(162), SHIELD_OF_LIGHT(163),
	//Cleric T2
	ENLIGHTENING_MEAL(164), RECALL_INSCRIPTION(165), SUNRAY(166), DIVINE_SENSE(167), BLESS(168),
	//Cleric T3
	CLEANSE(169, 3), LIGHT_READING(170, 3),
	//Priest T3
	HOLY_LANCE(171, 3), HALLOWED_GROUND(172, 3), MNEMONIC_PRAYER(173, 3),
	//Paladin T3
	LAY_ON_HANDS(174, 3), AURA_OF_PROTECTION(175, 3), WALL_OF_LIGHT(176, 3),
	//Ascended Form T4
	DIVINE_INTERVENTION(177, 4), JUDGEMENT(178, 4), FLASH(179, 4),
	//Trinity T4
	BODY_FORM(180, 4), MIND_FORM(181, 4), SPIRIT_FORM(182, 4),
	//Power of Many T4
	BEAMING_RAY(183, 4), LIFE_LINK(184, 4), STASIS(185, 4),

	//모드: 유물수집가 T1
	COLLECTORS_MEAL(224), COLLECTORS_INTUITION(225), RELIC_RESONANCE(226), RELIC_WARD(227),
	//유물수집가 T2
	ALCHEMISTS_MEAL(228), INSCRIBED_RELICS(229), CHARGE_CYCLE(230), EMERGENCY_CHARGE(231), QUICK_HANDS(232),
	//유물수집가 T3
	OVERCHARGE(233, 3), COLLECTORS_PRIDE(234, 3),
	//공명술사 T3
	RESONANT_BURST(235, 3), LINGERING_RESONANCE(236, 3), CHARGED_STRIKES(237, 3),
	//보관인 T3
	WARDING_RELICS(238, 3), STEADY_CHARGE(239, 3), REFLECTIVE_WARD(240, 3),

	//모드: 뱀파이어 T1 (매혹의 시선·박쥐 떼는 성배 기술을 줌)
	SANGUINE_MEAL(256), SHARP_FANGS(257), ENTHRALLING_GAZE(258), BAT_SWARM(259),
	//뱀파이어 T2 (피의 창·핏빛 장막·공포의 눈은 성배 기술을 줌)
	BLOOD_THIRST(260), MIST_BODY(261), BLOOD_LANCE(262), CRIMSON_VEIL(263), DREADFUL_EYES(264),
	//뱀파이어 T3 (피의 폭발은 성배 기술을 줌)
	DEEP_CUP(265, 3), BLOOD_NOVA(266, 3),
	//진조 흡혈귀 T3 (대흡혈은 성배 기술을 줌)
	BLOOD_FRENZY(267, 3), UNDYING_FLESH(268, 3), MASS_DRAIN(269, 3),
	//피의 지배자 T3 (핏빛 사슬은 성배 기술을 줌)
	OVERFLOWING_CUP(270, 3), TEMPERED_CUP(271, 3), BLOOD_CHAINS(272, 3),
	//뱀파이어 갑옷 능력 특성: 심장 꿰뚫기, 진조의 왕관, 불멸의 피
	PIERCING_STAKE(273, 4), BLOOD_HARVEST(274, 4), CRUEL_WOUND(275, 4),
	//진조의 왕관 옛 특성 (더 이상 쓰지 않음, 옛 저장을 읽기 위해 남겨 둠)
	ROYAL_PRESENCE(276, 4), ENDLESS_REIGN(277, 4), BLOOD_TRIBUTE(278, 4),
	//진조의 왕관 특성: 찍으면 왕관을 쓰는 동안 쓸 수 있는 성배 기술이 생김
	CROWN_RETINUE(334, 4), CROWN_CATACLYSM(335, 4), CROWN_THRONE(336, 4),
	FRESH_BLOOD(279, 4), BLOOD_RETURN(280, 4), ENDLESS_NIGHT(281, 4),

	//모드: 정령사 T1
	SPIRITED_MEAL(288), SPIRIT_INTUITION(289), CATALYST_SENSE(290), SPIRIT_WARD(291),
	//정령사 T2
	SPIRIT_FEAST(292), ELEMENTAL_RESONANCE(293), INSCRIBED_SPIRITS(294), SPIRIT_RESONANCE(295), SPIRIT_RELEASE(296),
	//정령사 T3
	ELEMENTAL_MASTERY(297, 3), SPIRIT_BOND(298, 3),
	//정령 부여사 T3
	TWIN_HARMONY(299, 3), SPIRIT_CONDUIT(300, 3), ANCHORED_SPIRITS(301, 3),
	//정령 계약자 T3
	GREATER_VITALITY(302, 3), SPIRIT_GATE(303, 3), SPIRIT_LINK(304, 3),

	//모드: 테이머 T1 (나눠 먹는 도시락 · 포획 감각 · 협공 · 곁을 지키는 유대)
	TAMERS_MEAL(352), CAPTURE_SENSE(353), PACK_TACTICS(354), BOND_GUARD(355),
	//테이머 T2 (함께 크기 · 훈련 교관 · 강인한 동료 · 빠른 휴식 · 약해진 적 포획)
	SHARED_GROWTH(356), DRILL_MASTER(357), HARDY_PARTNERS(358), QUICK_REST(359), WEAKENED_CAPTURE(360),
	//테이머 T3 (야성 해방 · 희귀 사냥꾼)
	FERAL_POWER(361, 3), RARE_HUNTER(362, 3),
	//무리 지휘관 T3 (큰 무리 · 무리 사냥 · 무리의 사기)
	LARGER_PACK(363, 2), PACK_HUNT(364, 3), PACK_MORALE(365, 3),
	//탐험가 T3 (넉넉한 가방 · 빠른 보충 · 덤으로 하나 더)
	BIGGER_BAG(366, 3), QUICK_REFILL(367, 3), DOUBLE_DIP(368, 3),
	//지휘관 T3 (필살 훈련 · 재빠른 호령 · 굳건한 방진)
	SIGNATURE_DRILL(369, 3), QUICK_COMMAND(370, 3), STEADY_GUARD(371, 3),
	//모드: 운명의 딜러 T3 (단골 손님 · 카드 카운팅 · 덤 카드)
	REGULAR_CUSTOMER(372, 3), CARD_COUNTING(373, 3), BONUS_CARD(374, 3),
	//모드: 하이 롤러 T3 (황금 손 · 현상금 · 캐시백)
	GOLDEN_TOUCH(400, 3), BOUNTY(401, 3), CASHBACK(402, 3),
	//모드: 도박사 갑옷 기술 운명의 동전 (기울어진 동전 · 더블 다운 · 렛 잇 라이드)
	LOADED_COIN(397, 4), DOUBLE_DOWN(398, 4), LET_IT_RIDE(399, 4),
	//모드: 쇼다운 (밑장빼기 · 판 키우기 · 쓸어 담기), 야바위 (늘어난 패 · 꽝! · 손은 눈보다 빠르다)
	BOTTOM_DEAL(487, 4), HIGH_STAKES(488, 4), RAKE_IN(489, 4),
	EXTRA_SHELLS(490, 4), JOKER_BOMB(491, 4), SHELL_FEINT(492, 4),
	//모드: 도박사 T1 (운수 좋은 식사 · 꾼의 눈썰미 · 첫 패 · 허세)
	LUCKY_MEAL(375), GAMBLERS_EYE(376), OPENING_HAND(377), GAMBLER_BLUFF(378),
	//도박사 T2 (축배 · 판돈 올리기 · 손기술 · 하우스 엣지 · 예비 카드)
	TOAST(379), RAISE_STAKES(380), SLEIGHT_OF_HAND(381), HOUSE_EDGE(382), SPARE_CARDS(383),
	//도박사 T3 (올인 · 연승)
	ALL_IN(384, 3), WINNING_STREAK(385, 3),
	//모드: 어나더 마스터 T1 (황금 만찬 · 하우스의 눈 · 금 간 아르카나 · 냉정한 응수)
	GILDED_FEAST(386), HOUSE_EYE(387), CRACKED_ARCANA(388), COLD_COUNTER(389),
	//마스터 T2 (이계의 공명 · 칩 이자 · 다시 섞기 · 승자의 여유 · 돌파의 비결)
	OTHERWORLD_RESONANCE(390), CHIP_INTEREST(391), RESHUFFLE(392), WINNERS_GRACE(393), BREAKTHROUGH_ART(394),
	//마스터 T3 (운명 거부 · 하우스 마스터)
	DEFY_FATE(395, 3), HOUSE_MASTER(396, 3),
	//마스터의 전직 (12-25): 칩 슈터 (거스름돈 · 도탄 · 두둑한 밑천) / 극한의 승부사 (벼랑 끝 승부 · 티끌 모아 태산 · 별의 위광)
	CHANGE_BACK(414, 3), RICOCHET(415, 3), DEEP_POCKETS(416, 3),
	CLIFF_EDGE(417, 3), GRAINS_TO_MOUNTAIN(418, 3), STAR_MAJESTY(419, 3),
	//모드: 사냥꾼 투척수 T3 (되돌려 잡기 · 묵직한 투척 · 뭐든지 투척)
	RETURNING_GRIP(420, 3), HEFTY_THROW(421, 3), ANYTHING_FLIES(422, 3),
	//모드: 도적 자객 T3 (12-25, items/BladeOil)
	CLINGING_BLEND(423, 3), LAYERED_COAT(424, 3), OPEN_WOUNDS(425, 3),
	//모드: 막대 장인 T3 — 겹장식 · 번갈아 쏘기 · 부품 발굴
	LAYERED_ORNAMENT(484, 3), ALTERNATING_CAST(485, 3), PART_SCAVENGER(486, 3),
	//모드: 어나더 테이머 '소환사' T1 (소환사의 간식 · 비전의 잉크 · 성좌의 연계 · 수호 문양)
	SUMMONERS_SNACK(403), ARCANE_INK(404), ASTRAL_LINK(405), WARD_SIGIL(406),
	//소환사 T2 (별빛 성장 · 소환 훈련 · 에테르 육체 · 공명하는 휴식 · 별의 배열)
	ASTRAL_GROWTH(407), SUMMON_DRILL(408), ETHER_BODY(409), RESONANT_REST(410), STAR_ALIGNMENT(411),
	//소환사 T3 (각성한 유대 · 결정의 메아리)
	AWAKENED_BOND(412, 3), CRYSTAL_ECHO(413, 3),
	//모드: 어나더 마법사 '마도사' (12-25, MagusTalents) T1 마력의 만찬 · 간결한 술식 · 마력 회수 · 두꺼운 막
	MANA_FEAST(426), TERSE_FORMULA(427), MANA_RECLAIM(428), THICK_FILM(429),
	//마도사 T2 넓은 그릇 · 도약의 여파 · 깊은 상처 · 명상 · 겹친 마탄
	WIDE_VESSEL(430), BLINK_KNACK(431), DEEP_GASH(432), STILL_MIND(433), TWIN_MISSILE(434),
	//마도사 T3 과부하 · 마력 치환 / 학파 공통 학파 심화 · 능숙한 시전 · 학파의 극의
	MANA_OVERLOAD(435, 3), MANA_SHUNT(436, 3),
	SCHOOL_MASTERY(437, 3), DEFT_CASTING(438, 3), SCHOOL_ESSENCE(439, 3),
	//마도사 T4 마력 해방: 쏟아지는 힘 · 얇아진 벽 · 이어지는 물결
	OUTPOURING(440, 4), THIN_WALLS(441, 4), ENDLESS_TIDE(442, 4),
	//모드: 어나더 전사 '기사단장' (12-25, KnightTalents) T1 야전 식사 · 인장의 맹세 · 기선 제압 · 굳건한 자세
	FIELD_MEAL(443), SEAL_OATH(444), OPENING_BLOW(445), FIRM_STANCE(446),
	//기사단장 T2 응수 · 빠른 전환 · 전장의 호흡 · 중갑 숙련 · 집중 유지
	ANSWERING_BLADE(447), QUICK_STANCE(448), BATTLE_BREATH(449), HEAVY_TRAINING(450), KEEN_FOCUS(451),
	//기사단장 T3 불굴 · 지휘관의 위압
	INDOMITABLE(452, 3), COMMANDING_PRESENCE(453, 3),
	//남부 쾌검술 (연격의 극치 · 파고들기 · 바람 가르기) / 동방 발도술 (깊은 납도 · 잔심 · 칼끝의 고요) / 왕실 근위 검술 (철벽의 서약 · 근위의 방패 · 엄중한 응징)
	FLURRY_PEAK(454, 3), DIVE_IN(455, 3), WIND_CUT(456, 3),
	DEEP_SHEATH(457, 3), LINGERING_MIND(458, 3), STILL_BLADE(459, 3),
	BULWARK_OATH(460, 3), ROYAL_SHIELD(461, 3), STERN_JUDGMENT(462, 3),
	TWIN_TUNING(481, 3), RESONANT_BLADES(482, 3), RETURNING_BLADE(483, 3),
	//변경 중검술 (12-29: 짓누르는 무게 · 넓은 칼날 · 산울림)
	CRUSHING_WEIGHT(493, 3), WIDE_BLADE(494, 3), MOUNTAIN_ECHO(495, 3),
	//기사단장 갑옷 능력 T4 (12-29) 공방일체: 맹공세 · 철옹성 · 물 흐르듯 / 오의: 비전 · 여세 · 결정타 / 오러 블레이드: 짙은 오러 · 검술의 정수 · 꺼지지 않는 오러
	ONSLAUGHT(496, 4), IRON_FORTRESS(497, 4), FLOWING_STANCE(498, 4),
	HIDDEN_LORE(499, 4), LASTING_MOMENTUM(500, 4), FINISHING_ART(501, 4),
	DENSE_AURA(502, 4), AURA_ESSENCE(503, 4), UNDYING_AURA(504, 4),
	//특수 전직 T3 (12-29): 검성 · 대마법사
	SAINT_RIPOSTE(505, 3), LAYERED_VEIL(506, 3), SWORD_TRUTH(507, 3),
	ELEMENT_RESONANCE(508, 3), SHIFTING_FORMULA(509, 3), COLLAPSE_MASTERY(510, 3),
	//유물수집가 갑옷 능력: 유물 개방 · 유물 폭주 (12-30)
	LINGERING_RELIC(512, 4), BRIMMING_RELIC(513, 4), RELIC_SHELTER(514, 4),
	QUICK_COOLING(515, 4), RELIC_SHARDS(516, 4), LAST_FLASH(517, 4),
	//모드: 테이머 갑옷 능력 T4 (12-26) 맹수 기승 / 짐승 떼의 질주 / 사냥 개시
	TRAMPLE(463, 4), JOINT_FANG(464, 4), LONG_RIDE(465, 4),
	WIDE_HERD(466, 4), THUNDER_HOOVES(467, 4), LEAD_THE_HERD(468, 4),
	SURROUND(469, 4), THROAT_BITE(470, 4), THRILL_OF_HUNT(471, 4),
	//모드: 소환사 갑옷 능력 T4 (12-26) 이차원의 문 / 강제 계약 / 전설 현현
	WIDER_GATE(472, 4), POURING_LEGION(473, 4), RIFT_PULL(474, 4),
	HARSH_TERMS(475, 4), EXTENDED_TERMS(476, 4), FINE_PRINT(477, 4),
	LINGERING_LEGEND(478, 4), ENTRANCE(479, 4), NAMED_LEGEND(480, 4),

	//모드: 마법 기사 T1
	ETHER_MEAL(305), WEAPON_SENSE(306), DEFT_HANDS(307), ETHER_VEIL(308),
	//마법 기사 T2
	WEAPON_ABSORB(309), SPELL_CONDENSE(310), FORM_ADAPTATION(311), GLOWING_CLAY(312), CLAY_RIPOSTE(313),
	//마법 기사 T3
	ETHER_TEMPERING(314, 3), LIGHT_FORM(315, 3),
	//에테르 기사 T3
	ETHER_RESERVOIR(316, 3), STARLIGHT_FLOW(317, 3), AFTERGLOW(318, 3),
	//형상 기사 T3
	FORM_RESONANCE(319, 3), SHIFTING_STRIKE(320, 3), ETHER_CIRCULATION(321, 3),
	//비검 기사 T3
	PINNING_THROW(322, 3), WHIRLING_RECALL(323, 3), FLASH_RETURN(324, 3),
	//정령사 갑옷 능력 T4: 정령 투사 / 정령 에너지 활성화 / 정령왕 소환
	SPIRIT_LEGION(325, 4), SPIRIT_CHAIN(326, 4), SPIRIT_BIND(327, 4),
	SURGE_DURATION(328, 4), SURGE_RESONANCE(329, 4), SURGE_FRENZY(330, 4),
	KING_MAJESTY(331, 4), KING_REIGN(332, 4), ROYAL_AEGIS(333, 4),
	//마법 기사 갑옷 능력 T4: 에테르 갑주 / 에테르 심화
	CLAY_LAYERS(337, 4), ETHER_WARD(338, 4), ETHER_THORNS(339, 4),
	ETHER_INTENSITY(340, 4), ETHER_RIPPLE(341, 4), ETHER_LINGER(342, 4),

	//universal T4
	HEROIC_ENERGY(26, 4), //See icon() and title() for special logic for this one
	//Ratmogrify T4
	RATSISTANCE(215, 4), RATLOMACY(216, 4), RATFORCEMENTS(217, 4);

	public static class ImprovisedProjectileCooldown extends FlavourBuff{
		public int icon() { return BuffIndicator.TIME; }
		public void tintIcon(Image icon) { icon.hardlight(0.15f, 0.2f, 0.5f); }
		public float iconFadePercent() { return Math.max(0, visualcooldown() / 50); }
	};
	public static class LethalMomentumTracker extends FlavourBuff{};
	public static class StrikingWaveTracker extends FlavourBuff{};
	public static class WandPreservationCounter extends CounterBuff{{revivePersists = true;}};
	public static class EmpoweredStrikeTracker extends FlavourBuff{
		//blast wave on-hit doesn't resolve instantly, so we delay detaching for it
		public boolean delayedDetach = false;
	};
	public static class ProtectiveShadowsTracker extends Buff {
		float barrierInc = 0.5f;

		@Override
		public boolean act() {
			//barrier every 2/1 turns, to a max of 3/5
			if (((Hero)target).hasTalent(Talent.PROTECTIVE_SHADOWS) && target.invisible > 0){
				Barrier barrier = Buff.affect(target, Barrier.class);
				if (barrier.shielding() < 1 + 2*((Hero)target).pointsInTalent(Talent.PROTECTIVE_SHADOWS)) {
					barrierInc += 0.5f * ((Hero) target).pointsInTalent(Talent.PROTECTIVE_SHADOWS);
				}
				if (barrierInc >= 1){
					barrierInc = 0;
					barrier.incShield(1);
				} else {
					barrier.incShield(0); //resets barrier decay
				}
			} else {
				detach();
			}
			spend( TICK );
			return true;
		}

		private static final String BARRIER_INC = "barrier_inc";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put( BARRIER_INC, barrierInc);
		}

		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			barrierInc = bundle.getFloat( BARRIER_INC );
		}
	}
	public static class BountyHunterTracker extends FlavourBuff{};
	public static class RejuvenatingStepsCooldown extends FlavourBuff{
		public int icon() { return BuffIndicator.TIME; }
		public void tintIcon(Image icon) { icon.hardlight(0f, 0.35f, 0.15f); }
		public float iconFadePercent() { return GameMath.gate(0, visualcooldown() / (15 - 5*Dungeon.hero.pointsInTalent(REJUVENATING_STEPS)), 1); }
	};
	public static class RejuvenatingStepsFurrow extends CounterBuff{{revivePersists = true;}};
	public static class SeerShotCooldown extends FlavourBuff{
		public int icon() { return target.buff(RevealedArea.class) != null ? BuffIndicator.NONE : BuffIndicator.TIME; }
		public void tintIcon(Image icon) { icon.hardlight(0.7f, 0.4f, 0.7f); }
		public float iconFadePercent() { return Math.max(0, visualcooldown() / 20); }
	};
	public static class SpiritBladesTracker extends FlavourBuff{};
	public static class PatientStrikeTracker extends Buff {
		public int pos;
		{ type = Buff.buffType.POSITIVE; }
		public int icon() { return BuffIndicator.TIME; }
		public void tintIcon(Image icon) { icon.hardlight(0.5f, 0f, 1f); }
		@Override
		public boolean act() {
			if (pos != target.pos) {
				detach();
			} else {
				spend(TICK);
			}
			return true;
		}
		private static final String POS = "pos";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(POS, pos);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			pos = bundle.getInt(POS);
		}
	};
	public static class AggressiveBarrierCooldown extends FlavourBuff{
		public int icon() { return BuffIndicator.TIME; }
		public void tintIcon(Image icon) { icon.hardlight(0.35f, 0f, 0.7f); }
		public float iconFadePercent() { return Math.max(0, visualcooldown() / 50); }
	};
	public static class LiquidAgilEVATracker extends TargetActTriggerBuff {}
	public static class LiquidAgilACCTracker extends FlavourBuff{
		public int uses;

		{ type = buffType.POSITIVE; }
		public int icon() { return BuffIndicator.INVERT_MARK; }
		public void tintIcon(Image icon) { icon.hardlight(0.5f, 0f, 1f); }
		public float iconFadePercent() { return Math.max(0, 1f - (visualcooldown() / 5)); }

		private static final String USES = "uses";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(USES, uses);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			uses = bundle.getInt(USES);
		}
	};
	public static class LethalHasteCooldown extends FlavourBuff{
		public int icon() { return BuffIndicator.TIME; }
		public void tintIcon(Image icon) { icon.hardlight(0.35f, 0f, 0.7f); }
		public float iconFadePercent() { return Math.max(0, visualcooldown() / 100); }
	};
	public static class SwiftEquipCooldown extends FlavourBuff{
		public boolean secondUse;
		public boolean hasSecondUse(){
			return secondUse;
		}

		public int icon() { return BuffIndicator.TIME; }
		public void tintIcon(Image icon) {
			if (hasSecondUse()) icon.hardlight(0.85f, 0f, 1.0f);
			else                icon.hardlight(0.35f, 0f, 0.7f);
		}
		public float iconFadePercent() { return GameMath.gate(0, visualcooldown() / 20f, 1); }

		private static final String SECOND_USE = "second_use";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(SECOND_USE, secondUse);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			secondUse = bundle.getBoolean(SECOND_USE);
		}
	};
	public static class DeadlyFollowupTracker extends FlavourBuff{
		public int object;
		{ type = Buff.buffType.POSITIVE; }
		public int icon() { return BuffIndicator.INVERT_MARK; }
		public void tintIcon(Image icon) { icon.hardlight(0.5f, 0f, 1f); }
		public float iconFadePercent() { return Math.max(0, 1f - (visualcooldown() / 5)); }
		private static final String OBJECT    = "object";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(OBJECT, object);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			object = bundle.getInt(OBJECT);
		}
	}
	public static class PreciseAssaultTracker extends FlavourBuff{
		{ type = buffType.POSITIVE; }
		public int icon() { return BuffIndicator.INVERT_MARK; }
		public void tintIcon(Image icon) { icon.hardlight(1f, 1f, 0.0f); }
		public float iconFadePercent() { return Math.max(0, 1f - (visualcooldown() / 5)); }
	};
	public static class VariedChargeTracker extends Buff{
		public Class weapon;

		private static final String WEAPON    = "weapon";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(WEAPON, weapon);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			weapon = bundle.getClass(WEAPON);
		}
	}
	public static class CombinedLethalityAbilityTracker extends FlavourBuff{
		public MeleeWeapon weapon;
	};
	public static class CombinedEnergyAbilityTracker extends FlavourBuff{
		public boolean monkAbilused = false;
		public boolean wepAbilUsed = false;

		private static final String MONK_ABIL_USED  = "monk_abil_used";
		private static final String WEP_ABIL_USED   = "wep_abil_used";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(MONK_ABIL_USED, monkAbilused);
			bundle.put(WEP_ABIL_USED, wepAbilUsed);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			monkAbilused = bundle.getBoolean(MONK_ABIL_USED);
			wepAbilUsed = bundle.getBoolean(WEP_ABIL_USED);
		}
	}
	public static class CounterAbilityTacker extends FlavourBuff{}
	public static class SatiatedSpellsTracker extends Buff{
		@Override
		public int icon() {
			return BuffIndicator.SPELL_FOOD;
		}
	}
	//used for metamorphed searing light
	public static class SearingLightCooldown extends FlavourBuff{
		@Override
		public int icon() {
			return BuffIndicator.TIME;
		}
		public void tintIcon(Image icon) { icon.hardlight(0f, 0f, 1f); }
		public float iconFadePercent() { return Math.max(0, visualcooldown() / 20); }
	}

	int icon;
	int maxPoints;

	// tiers 1/2/3/4 start at levels 2/7/13/21
	public static int[] tierLevelThresholds = new int[]{0, 2, 7, 13, 21, 31};

	Talent( int icon ){
		this(icon, 2);
	}

	Talent( int icon, int maxPoints ){
		this.icon = icon;
		this.maxPoints = maxPoints;
	}

	public int icon(){
		if (this == HEROIC_ENERGY){
			if (Ratmogrify.useRatroicEnergy){
				return 218;
			}
			HeroClass cls = Dungeon.hero != null ? Dungeon.hero.heroClass : GamesInProgress.selectedClass;
			switch (cls){
				case WARRIOR: default:
					return 26;
				case MAGE:
					return 58;
				case ROGUE: case COLLECTOR: case GAMBLER:   //모드: 도적 특성을 빌려 쓰는 영웅은 도적의 영웅 기운 아이콘
					return 90;
				case HUNTRESS:
					return 122;
				case DUELIST:
					return 154;
				case CLERIC:
					return 186;
				case VAMPIRE:
					return 282;
				case MAGIC_KNIGHT:
					return 343;
			}
		} else {
			return icon;
		}
	}

	public int maxPoints(){
		return maxPoints;
	}

	public String title(){
		if (this == HEROIC_ENERGY && Ratmogrify.useRatroicEnergy){
			return Messages.get(this, name() + ".rat_title");
		}
		return Messages.get(this, name() + ".title");
	}

	public final String desc(){
		return desc(false);
	}

	public String desc(boolean metamorphed){
		//모드: 부러진 인장이 없는 마법 기사에게는 인장 대신 에테르 막에 작용하는 특성의 설명
		if (this == LETHAL_DEFENSE && Dungeon.hero != null && Dungeon.hero.heroClass == HeroClass.MAGIC_KNIGHT){
			String mkDesc = Messages.get(this, name() + ".mk_desc");
			if (!mkDesc.equals(Messages.NO_TEXT_FOUND)) return mkDesc;
		}
		if (metamorphed){
			String metaDesc = Messages.get(this, name() + ".meta_desc");
			if (!metaDesc.equals(Messages.NO_TEXT_FOUND)){
				return Messages.get(this, name() + ".desc") + "\n\n" + metaDesc;
			}
		}
		return Messages.get(this, name() + ".desc");
	}

	public static void onTalentUpgraded( Hero hero, Talent talent ){
		//모드: 강인한 동료 - 동료들의 최대 체력을 바로 다시 셈
		if (talent == HARDY_PARTNERS || talent == ETHER_BODY){
			com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule cap = com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule.get();
			if (cap != null) cap.refreshPartners();
		}
		if (talent == WEAPON_SENSE && !ShardOfOblivion.passiveIDDisabled()){
			if (hero.belongings.weapon() != null && weaponSense(hero, hero.belongings.weapon())) hero.belongings.weapon().identify();
			if (hero.belongings.armor() != null && weaponSense(hero, hero.belongings.armor())) hero.belongings.armor().identify();
		}
		if (talent == ETHER_TEMPERING){
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay.onTemperingUpgraded(hero);
		}
		//for metamorphosis
		if (talent == IRON_WILL && hero.heroClass != HeroClass.WARRIOR){
			Buff.affect(hero, BrokenSeal.WarriorShield.class);
		}

		if (talent == VETERANS_INTUITION && hero.pointsInTalent(VETERANS_INTUITION) == 2){
			if (hero.belongings.armor() != null && !ShardOfOblivion.passiveIDDisabled())  {
				hero.belongings.armor.identify();
			}
		}
		if (talent == THIEFS_INTUITION && hero.pointsInTalent(THIEFS_INTUITION) == 2){
			if (hero.belongings.ring instanceof Ring && !ShardOfOblivion.passiveIDDisabled()) {
				hero.belongings.ring.identify();
			}
			if (hero.belongings.misc instanceof Ring && !ShardOfOblivion.passiveIDDisabled()) {
				hero.belongings.misc.identify();
			}
			for (Item item : Dungeon.hero.belongings){
				if (item instanceof Ring){
					((Ring) item).setKnown();
				}
			}
		}
		if (talent == THIEFS_INTUITION && hero.pointsInTalent(THIEFS_INTUITION) == 1){
			if (hero.belongings.ring instanceof Ring) hero.belongings.ring.setKnown();
			if (hero.belongings.misc instanceof Ring) ((Ring) hero.belongings.misc).setKnown();
		}
		if (talent == ADVENTURERS_INTUITION && hero.pointsInTalent(ADVENTURERS_INTUITION) == 2){
			if (hero.belongings.weapon() != null && !ShardOfOblivion.passiveIDDisabled()){
				hero.belongings.weapon().identify();
			}
			if (hero.belongings.secondWep() != null && !ShardOfOblivion.passiveIDDisabled()){
				hero.belongings.secondWep().identify();
			}
		}

		if (talent == PROTECTIVE_SHADOWS && hero.invisible > 0){
			Buff.affect(hero, Talent.ProtectiveShadowsTracker.class);
		}

		if (talent == LIGHT_CLOAK && hero.heroClass == HeroClass.ROGUE){
			for (Item item : Dungeon.hero.belongings.backpack){
				if (item instanceof CloakOfShadows){
					if (!hero.belongings.lostInventory() || item.keptThroughLostInventory()) {
						((CloakOfShadows) item).activate(Dungeon.hero);
					}
				}
			}
		}

		if (talent == HEIGHTENED_SENSES || talent == FARSIGHT || talent == DIVINE_SENSE){
			Dungeon.observe();
			Dungeon.hero.checkVisibleMobs();
		}

		if (talent == TWIN_UPGRADES || talent == DESPERATE_POWER
				|| talent == STRONGMAN || talent == DURABLE_PROJECTILES
				|| talent == OVERFLOWING_CUP || talent == TEMPERED_CUP){
			Item.updateQuickslot();
		}

		if (talent == UNENCUMBERED_SPIRIT && hero.pointsInTalent(talent) == 3){
			Item toGive = new ClothArmor().identify();
			if (!toGive.collect()){
				Dungeon.level.drop(toGive, hero.pos).sprite.drop();
			}
			toGive = new Gloves().identify();
			if (!toGive.collect()){
				Dungeon.level.drop(toGive, hero.pos).sprite.drop();
			}
		}

		if (talent == LIGHT_READING && hero.heroClass == HeroClass.CLERIC){
			for (Item item : Dungeon.hero.belongings.backpack){
				if (item instanceof HolyTome){
					if (!hero.belongings.lostInventory() || item.keptThroughLostInventory()) {
						((HolyTome) item).activate(Dungeon.hero);
					}
				}
			}
		}

		//if we happen to have spirit form applied with a ring of might
		if (talent == SPIRIT_FORM){
			Dungeon.hero.updateHT(false);
		}
	}

	public static class CachedRationsDropped extends CounterBuff{{revivePersists = true;}};
	public static class NatureBerriesDropped extends CounterBuff{{revivePersists = true;}};

	public static void onFoodEaten( Hero hero, float foodVal, Item foodSource ){
		//모드: 도박사 운수 좋은 식사 · 축배
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onFoodEaten( hero );
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onFoodEatenToast( hero );
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.onFoodEaten( hero );   //모드: 마스터 황금 만찬
		MagusTalents.onFoodEaten( hero );    //모드: 마도사 마력의 만찬
		KnightTalents.onFoodEaten( hero );   //모드: 기사단장 야전 식사
		//모드: 테이머의 나눠 먹는 도시락
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner.onFoodEaten( hero );
		if (hero.hasTalent(ETHER_MEAL)){
			//마력 식사: 다음 근접 공격 2/3번에 마력이 실림
			EtherCharge.gain(hero, 1 + hero.pointsInTalent(ETHER_MEAL));
		}
		if (hero.hasTalent(SPIRITED_MEAL)){
			//정령의 식사: 다음 정령 탄 3/5발의 정령 능력이 1.5배
			Buff.affect(hero, SpiritedMeal.class).reset(1 + 2*hero.pointsInTalent(SPIRITED_MEAL));
			if (hero.sprite != null) hero.sprite.emitter().burst(com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle.GENERAL, 8);
		}
		if (hero.hasTalent(SPIRIT_FEAST)){
			//정령의 잔치: 완드에 깃든 정령 하나당 체력 3/5 회복
			com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand wand = hero.belongings.getItem(com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.class);
			int n = wand != null ? wand.spiritCount() : 0;
			int healing = Math.min(n * (1 + 2*hero.pointsInTalent(SPIRIT_FEAST)), hero.HT - hero.HP);
			if (healing > 0){
				hero.HP += healing;
				if (hero.sprite != null) hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(healing), FloatingText.HEALING);
			}
		}
		if (hero.hasTalent(SANGUINE_MEAL)){
			//성배에 생명력 3/5
			com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail.gainLife(hero, 1 + 2 * hero.pointsInTalent(SANGUINE_MEAL));
		}
		if (hero.hasTalent(COLLECTORS_MEAL)){
			//3/5 체력 회복
			int healing = 1 + 2 * hero.pointsInTalent(COLLECTORS_MEAL);
			hero.HP = Math.min(hero.HP + healing, hero.HT);
			if (hero.sprite != null) hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(healing), FloatingText.HEALING);
		}
		if (hero.hasTalent(ALCHEMISTS_MEAL)){
			//4/6턴 동안 유물 충전
			ArtifactRecharge recharge = Buff.affect( hero, ArtifactRecharge.class);
			if (recharge.left() < 2 + 2*hero.pointsInTalent(ALCHEMISTS_MEAL)){
				recharge.set(2 + 2*hero.pointsInTalent(ALCHEMISTS_MEAL)).ignoreHornOfPlenty = foodSource instanceof HornOfPlenty;
			}
		}
		if (hero.hasTalent(HEARTY_MEAL)){
			//4/6 HP healed, when hero is below 33% health (with a little rounding up)
			if (hero.HP/(float)hero.HT < 0.334f) {
				int healing = 2 + 2 * hero.pointsInTalent(HEARTY_MEAL);
				hero.HP = Math.min(hero.HP + healing, hero.HT);
				hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(healing), FloatingText.HEALING);

			}
		}
		if (hero.hasTalent(IRON_STOMACH)){
			Buff.affect(hero, WarriorFoodImmunity.class);
		}
		if (hero.hasTalent(EMPOWERING_MEAL)){
			//2/3 bonus wand damage for next 3 zaps
			Buff.affect( hero, WandEmpower.class).set(1 + hero.pointsInTalent(EMPOWERING_MEAL), 3);
			ScrollOfRecharging.charge( hero );
		}
		int wandChargeTurns = 0;
		if (hero.hasTalent(ENERGIZING_MEAL)){
			//5/8 turns of recharging
			wandChargeTurns += 2 + 3*hero.pointsInTalent(ENERGIZING_MEAL);
		}
		int artifactChargeTurns = 0;
		if (hero.hasTalent(MYSTICAL_MEAL)){
			//3/5 turns of recharging
			artifactChargeTurns += 1 + 2*hero.pointsInTalent(MYSTICAL_MEAL);
		}
		if (hero.hasTalent(INVIGORATING_MEAL)){
			//effectively 1/2 turns of haste
			Buff.prolong( hero, Haste.class, 0.67f+hero.pointsInTalent(INVIGORATING_MEAL));
		}
		if (hero.hasTalent(STRENGTHENING_MEAL)){
			//3 bonus physical damage for next 2/3 attacks
			Buff.affect( hero, PhysicalEmpower.class).set(3, 1 + hero.pointsInTalent(STRENGTHENING_MEAL));
		}
		if (hero.hasTalent(FOCUSED_MEAL)){
			if (hero.heroClass == HeroClass.DUELIST){
				//0.67/1 charge for the duelist
				Buff.affect( hero, MeleeWeapon.Charger.class ).gainCharge((hero.pointsInTalent(FOCUSED_MEAL)+1)/3f);
				ScrollOfRecharging.charge( hero );
			} else {
				// lvl/3 / lvl/2 bonus dmg on next hit for other classes
				Buff.affect( hero, PhysicalEmpower.class).set(Math.round(hero.lvl / (4f - hero.pointsInTalent(FOCUSED_MEAL))), 1);
			}
		}
		if (hero.hasTalent(SATIATED_SPELLS)){
			if (hero.heroClass == HeroClass.CLERIC) {
				Buff.affect(hero, SatiatedSpellsTracker.class);
			} else {
				//3/5 shielding, delayed up to 10 turns
				int amount = 1 + 2*hero.pointsInTalent(SATIATED_SPELLS);
				Barrier b = Buff.affect(hero, Barrier.class);
				if (b.shielding() <= amount){
					b.setShield(amount);
					b.delay(Math.max(10-b.cooldown(), 0));
				}
			}
		}
		if (hero.hasTalent(ENLIGHTENING_MEAL)){
			if (hero.heroClass == HeroClass.CLERIC) {
				HolyTome tome = hero.belongings.getItem(HolyTome.class);
				if (tome != null) {
					// 2/3 of a charge at +1, 1 full charge at +2
					tome.directCharge( (1+hero.pointsInTalent(ENLIGHTENING_MEAL))/3f );
					ScrollOfRecharging.charge(hero);
				}
			} else {
				//2/3 turns of recharging, both kinds
				wandChargeTurns += 1 + hero.pointsInTalent(ENLIGHTENING_MEAL);
				artifactChargeTurns += 1 + hero.pointsInTalent(ENLIGHTENING_MEAL);
			}
		}

		//we process these at the end as they can stack together from some talents
		if (wandChargeTurns > 0){
			Buff.prolong( hero, Recharging.class, wandChargeTurns );
			ScrollOfRecharging.charge( hero );
			SpellSprite.show(hero, SpellSprite.CHARGE);
		}
		if (artifactChargeTurns > 0){
			ArtifactRecharge buff = Buff.affect( hero, ArtifactRecharge.class);
			if (buff.left() < artifactChargeTurns){
				buff.set(artifactChargeTurns).ignoreHornOfPlenty = foodSource instanceof HornOfPlenty;
			}
			ScrollOfRecharging.charge( hero );
			SpellSprite.show(hero, SpellSprite.CHARGE, 0, 1, 1);
		}
	}

	public static class WarriorFoodImmunity extends TargetActTriggerBuff {}

	public static float itemIDSpeedFactor( Hero hero, Item item ){
		float factor = 1f;

		// Affected by both Warrior(1.75x/2.5x) and Duelist(2.5x/inst.) talents
		if (item instanceof MeleeWeapon){
			factor *= 1f + 1.5f*hero.pointsInTalent(ADVENTURERS_INTUITION); //instant at +2 (see onItemEquipped)
			factor *= 1f + 0.75f*hero.pointsInTalent(VETERANS_INTUITION);
		}
		// Affected by both Warrior(2.5x/inst.) and Duelist(1.75x/2.5x) talents
		if (item instanceof Armor){
			factor *= 1f + 0.75f*hero.pointsInTalent(ADVENTURERS_INTUITION);
			factor *= 1f + hero.pointsInTalent(VETERANS_INTUITION); //instant at +2 (see onItemEquipped)
		}
		// 3x/instant for Mage (see Wand.wandUsed())
		if (item instanceof Wand){
			factor *= 1f + 2.0f*hero.pointsInTalent(SCHOLARS_INTUITION);
		}
		// 3x/instant speed with Huntress talent (see MissileWeapon.proc)
		if (item instanceof MissileWeapon){
			factor *= 1f + 2.0f*hero.pointsInTalent(SURVIVALISTS_INTUITION);
		}
		// 2x/instant for Rogue (see onItemEqupped), also id's type on equip/on pickup
		if (item instanceof Ring){
			factor *= 1f + hero.pointsInTalent(THIEFS_INTUITION);
		}
		return factor;
	}

	public static void onPotionUsed( Hero hero, int cell, float factor ){
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onConsumableUsed( hero );   //모드: 도박사 판돈 올리기
		if (hero.hasTalent(LIQUID_WILLPOWER)){
			// 6.5/10% of max HP
			int shieldToGive = Math.round( factor * hero.HT * (0.030f + 0.035f*hero.pointsInTalent(LIQUID_WILLPOWER)));
			hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(shieldToGive), FloatingText.SHIELDING);
			Buff.affect(hero, Barrier.class).setShield(shieldToGive);
		}
		if (hero.hasTalent(LIQUID_NATURE)){
			ArrayList<Integer> grassCells = new ArrayList<>();
			for (int i : PathFinder.NEIGHBOURS9){
				grassCells.add(cell+i);
			}
			Random.shuffle(grassCells);
			for (int grassCell : grassCells){
				Char ch = Actor.findChar(grassCell);
				if (ch != null && ch.alignment == Char.Alignment.ENEMY){
					//1/2 turns of roots
					Buff.affect(ch, Roots.class, factor * hero.pointsInTalent(LIQUID_NATURE));
				}
				if (Dungeon.level.map[grassCell] == Terrain.EMPTY ||
						Dungeon.level.map[grassCell] == Terrain.EMBERS ||
						Dungeon.level.map[grassCell] == Terrain.EMPTY_DECO){
					Level.set(grassCell, Terrain.GRASS);
					GameScene.updateMap(grassCell);
				}
				CellEmitter.get(grassCell).burst(LeafParticle.LEVEL_SPECIFIC, 4);
			}
			// 4/6 cells total
			int totalGrassCells = (int) (factor * (2 + 2 * hero.pointsInTalent(LIQUID_NATURE)));
			while (grassCells.size() > totalGrassCells){
				grassCells.remove(0);
			}
			for (int grassCell : grassCells){
				int t = Dungeon.level.map[grassCell];
				if ((t == Terrain.EMPTY || t == Terrain.EMPTY_DECO || t == Terrain.EMBERS
						|| t == Terrain.GRASS || t == Terrain.FURROWED_GRASS)
						&& Dungeon.level.plants.get(grassCell) == null){
					Level.set(grassCell, Terrain.HIGH_GRASS);
					GameScene.updateMap(grassCell);
				}
			}
			Dungeon.observe();
		}
		if (hero.hasTalent(LIQUID_AGILITY)){
			//if factor > 1 then we persist for a bit after hero acting
			Buff.affect(hero, LiquidAgilEVATracker.class).addExtraTime(factor-1);
			if (factor >= 0.5f){
				Buff.prolong(hero, LiquidAgilACCTracker.class, 5f).uses = Math.round(factor);
			}
		}
	}

	public static void onScrollUsed( Hero hero, int pos, float factor, Class<?extends Item> cls ){
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onConsumableUsed( hero );   //모드: 도박사 판돈 올리기
		com.shatteredpixel.shatteredpixeldungeon.items.gacha.ThemeFx.onScrollRead( hero );   //모드: 사서의 로브
		if (hero.hasTalent(SPELL_CONDENSE)){
			//주문 응집: 다음 근접 공격 2/3번에 마력이 실림
			EtherCharge.gain(hero, Math.round(factor * (1 + hero.pointsInTalent(SPELL_CONDENSE))));
		}
		if (hero.hasTalent(INSCRIBED_SPIRITS)
				&& com.watabou.utils.Random.Float() < factor * hero.pointsInTalent(INSCRIBED_SPIRITS) / 3f){
			//정령 문자: 1/3, 2/3 확률로 발밑에 강한 정령의 기운이 남음 (깃들이기 촉매)
			Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant> r;
			float roll = com.watabou.utils.Random.Float();
			if (roll < 0.1f)       r = com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant.Chaos.class;
			else if (roll < 0.4f)  r = com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant.Flame.class;
			else if (roll < 0.7f)  r = com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant.Frost.class;
			else                   r = com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant.Shock.class;
			GameScene.add(com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob.seed(pos,
					com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant.DURATION, r));
			if (hero.sprite != null) hero.sprite.emitter().burst(Speck.factory(Speck.LIGHT), 5);
		}
		if (hero.hasTalent(INSCRIBED_RELICS)){
			//2/3턴 동안 유물 충전
			Buff.affect(hero, ArtifactRecharge.class).extend(factor * (1 + hero.pointsInTalent(INSCRIBED_RELICS)));
		}
		if (hero.hasTalent(INSCRIBED_POWER)){
			// 2/3 empowered wand zaps
			Buff.affect(hero, ScrollEmpower.class).reset((int) (factor * (1 + hero.pointsInTalent(INSCRIBED_POWER))));
		}
		if (hero.hasTalent(INSCRIBED_STEALTH)){
			// 3/5 turns of stealth
			Buff.affect(hero, Invisibility.class, factor * (1 + 2*hero.pointsInTalent(INSCRIBED_STEALTH)));
			Sample.INSTANCE.play( Assets.Sounds.MELD );
		}
		if (hero.hasTalent(RECALL_INSCRIPTION) && Scroll.class.isAssignableFrom(cls) && cls != ScrollOfUpgrade.class){
			if (hero.heroClass == HeroClass.CLERIC){
				Buff.prolong(hero, RecallInscription.UsedItemTracker.class, hero.pointsInTalent(RECALL_INSCRIPTION) == 2 ? 300 : 10).item = cls;
			} else {
				// 10/15%
				if (Random.Int(20) < 1 + hero.pointsInTalent(RECALL_INSCRIPTION)){
					Reflection.newInstance(cls).collect();
					GLog.p(Messages.get(Talent.class, RECALL_INSCRIPTION.name() + ".refunded"));
				}
			}
		}
	}

	public static void onRunestoneUsed( Hero hero, int pos, Class<?extends Item> cls ){
		if (hero.hasTalent(RECALL_INSCRIPTION) && Runestone.class.isAssignableFrom(cls)){
			if (hero.heroClass == HeroClass.CLERIC){
				Buff.prolong(hero, RecallInscription.UsedItemTracker.class, hero.pointsInTalent(RECALL_INSCRIPTION) == 2 ? 300 : 10).item = cls;
			} else {

				//don't trigger on 1st intuition use
				if (cls.equals(StoneOfIntuition.class) && hero.buff(StoneOfIntuition.IntuitionUseTracker.class) != null){
					return;
				}
				// 10/15%
				if (Random.Int(20) < 1 + hero.pointsInTalent(RECALL_INSCRIPTION)){
					Reflection.newInstance(cls).collect();
					GLog.p(Messages.get(Talent.class, RECALL_INSCRIPTION.name() + ".refunded"));
				}
			}
		}
	}

	//장착한 모든 유물을 amount턴 분량만큼 충전
	public static void chargeArtifacts( Hero hero, float amount ){
		for (Buff b : hero.buffs()){
			if (b instanceof Artifact.ArtifactBuff && !((Artifact.ArtifactBuff) b).isCursed()){
				((Artifact.ArtifactBuff) b).charge(hero, amount);
			}
		}
	}

	//적이 쓰러졌을 때
	public static void onEnemySlain( Hero hero ){
		if (hero.hasTalent(CHARGE_CYCLE)){
			//1/2턴 분량 충전
			chargeArtifacts(hero, hero.pointsInTalent(CHARGE_CYCLE));
		}
	}

	//영웅이 피해를 받은 뒤
	//원소 감응: 액화 화염·서리 물약이 깨진 자리에 화염·서리 정령의 기운이 15/30턴 남음
	public static void onElementalPotion( int cell, Class<? extends com.shatteredpixel.shatteredpixeldungeon.actors.blobs.SpiritRemnant> remnant ){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.hasTalent(ELEMENTAL_RESONANCE)) return;
		GameScene.add(com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob.seed(cell, 15*hero.pointsInTalent(ELEMENTAL_RESONANCE), remnant));
	}

	public static void onHeroDamaged( Hero hero ){
		if (hero.hasTalent(ETHER_VEIL) && hero.isAlive() && hero.HP < hero.HT/2
				&& hero.buff(EtherVeilCooldown.class) == null){
			//에테르 막: 최대 체력의 10/15% 방어막, 50턴 대기
			int shield = Math.max(1, Math.round(hero.HT * (0.05f + 0.05f*hero.pointsInTalent(ETHER_VEIL))));
			Buff.affect(hero, Barrier.class).setShield(shield);
			Buff.affect(hero, EtherVeilCooldown.class, 50f);
			if (hero.sprite != null){
				new Flare( 6, 24 ).color(0xB8A4FF, true).show( hero.sprite, 1.2f );
				hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(shield), FloatingText.SHIELDING);
			}
		}
		if (hero.hasTalent(SPIRIT_WARD) && hero.isAlive() && hero.HP < hero.HT/2
				&& hero.buff(SpiritWardCooldown.class) == null){
			//정령의 보호막: 완드 가운데 칸의 정령이 영웅을 감쌈. 최대 체력의 10/15%, 50턴 대기
			com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand wand = hero.belongings.getItem(com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.class);
			if (wand != null && wand.active() != null){
				int shield = Math.max(1, Math.round(hero.HT * (0.05f + 0.05f*hero.pointsInTalent(SPIRIT_WARD))));
				Buff.affect(hero, Barrier.class).setShield(shield);
				Buff.affect(hero, SpiritWardCooldown.class, 50f);
				if (hero.sprite != null){
					hero.sprite.centerEmitter().burst(wand.active().particle(), 12);
					hero.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString(shield), FloatingText.SHIELDING);
				}
			}
		}
		if (hero.hasTalent(EMERGENCY_CHARGE) && hero.isAlive() && hero.HP < hero.HT/2
				&& hero.buff(EmergencyChargeCooldown.class) == null){
			//5/8턴 분량 충전, 100턴 대기
			chargeArtifacts(hero, 2 + 3*hero.pointsInTalent(EMERGENCY_CHARGE));
			Buff.affect(hero, EmergencyChargeCooldown.class, 100f);
			if (hero.sprite != null) hero.sprite.emitter().burst(Speck.factory(Speck.LIGHT), 6);
		}
	}

	//영웅이 근접 공격을 받았을 때
	public static void onHeroDefended( Hero hero, Char enemy ){
	}

	public static class EmergencyChargeCooldown extends FlavourBuff{}

	//검투사의 '치명적인 방어': 필살기로 적을 쓰러뜨렸을 때.
	//모드: 마법 기사는 부러진 인장이 없어서, 인장 대신 에테르 막의 대기 시간(50턴)이 같은 비율(1/3, 2/3, 전부)만큼 줄어듦
	public static void lethalDefense( Hero hero ){
		float frac = hero.pointsInTalent(LETHAL_DEFENSE)/3f;
		if (frac <= 0) return;
		if (hero.heroClass == HeroClass.MAGIC_KNIGHT && hero.buff(BrokenSeal.WarriorShield.class) == null){
			EtherVeilCooldown cd = hero.buff(EtherVeilCooldown.class);
			if (cd != null){
				float left = cd.cooldown() - 50f * frac;
				cd.detach();
				if (left > 0.5f) Buff.affect(hero, EtherVeilCooldown.class, left);
			}
			return;
		}
		Buff.affect(hero, BrokenSeal.WarriorShield.class).reduceCooldown(frac);
	}
	//모드: 마법 기사
	public static class EtherVeilCooldown extends FlavourBuff{}
	//마력 식사·주문 응집: 다음 근접 공격 몇 번에 마력이 실림
	public static class EtherCharge extends Buff {
		{ type = buffType.POSITIVE; }
		private int left = 0;
		public static void gain( Hero hero, int n ){
			if (n <= 0) return;
			EtherCharge c = Buff.affect(hero, EtherCharge.class);
			c.left = Math.min(6, c.left + n);
			if (hero.sprite != null) hero.sprite.emitter().burst(Speck.factory(Speck.LIGHT), 6);
		}
		public void use(){ if (--left <= 0) detach(); }
		@Override public int icon() { return BuffIndicator.WEAPON; }
		@Override public void tintIcon( Image icon ) { icon.hardlight( 0.75f, 0.6f, 1f ); }
		@Override public String iconTextDisplay() { return Integer.toString( left ); }
		@Override public String desc() { return Messages.get( this, "desc", left ); }
		@Override public void storeInBundle( com.watabou.utils.Bundle b ) { super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( com.watabou.utils.Bundle b ) { super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}
	//형태 적응: 모양을 바꾼 뒤 잠시 정확도·회피 1.25배
	public static class FormAdaptation extends FlavourBuff {
		{ type = buffType.POSITIVE; }
		public static final float BONUS = 1.25f;
		@Override public int icon() { return BuffIndicator.MOMENTUM; }
		@Override public void tintIcon( Image icon ) { icon.hardlight( 0.7f, 0.6f, 1f ); }
		@Override public float iconFadePercent() { return Math.max(0, 1f - visualcooldown() / 6f); }
		@Override public String desc() { return Messages.get( this, "desc", dispTurns() ); }
	}
	//반격의 점토: 적의 근접 공격을 피하면 점토가 반사적으로 그 적을 벰 (기본 공격의 30% / 50%, 방어 무시)
	public static void onHeroDodged( Hero hero, Char enemy ){
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onHeroDodged( hero );   //모드: 도박사 허세
		if (enemy == null || !enemy.isAlive() || !hero.hasTalent(CLAY_RIPOSTE)) return;
		if (!(hero.belongings.weapon() instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay)) return;
		if (!Dungeon.level.adjacent(hero.pos, enemy.pos)) return;
		float mult = hero.pointsInTalent(CLAY_RIPOSTE) >= 2 ? 0.5f : 0.3f;
		int dmg = Math.max(1, Math.round(hero.damageRoll() * mult));
		enemy.damage(dmg, hero);
		if (enemy.sprite != null){
			com.shatteredpixel.shatteredpixeldungeon.effects.RiftSlash.at(enemy.sprite, 0.7f);
			enemy.sprite.flash();
		}
		com.watabou.noosa.audio.Sample.INSTANCE.play(com.shatteredpixel.shatteredpixeldungeon.Assets.Sounds.HIT_SLASH, 0.8f, 1.3f);
	}

	//모드: 정령사
	public static class SpiritWardCooldown extends FlavourBuff{}
	public static class SpiritedMeal extends Buff {
		{ type = buffType.POSITIVE; }
		private int left = 0;
		public void reset( int n ){ left = Math.max( left, n ); }
		public void use(){ if (--left <= 0) detach(); }
		@Override public int icon() { return BuffIndicator.WAND; }
		@Override public void tintIcon( Image icon ) { icon.hardlight( 0.4f, 1f, 0.5f ); }
		@Override public String iconTextDisplay() { return Integer.toString( left ); }
		@Override public String desc() { return Messages.get( this, "desc", left ); }
		@Override public void storeInBundle( com.watabou.utils.Bundle b ) { super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( com.watabou.utils.Bundle b ) { super.restoreFromBundle( b ); left = b.getInt( "left" ); }
	}
	public static class QuickHandsCooldown extends FlavourBuff{}
	public static class RelicResonanceTracker extends FlavourBuff{}

	//공명술사: 유물을 쓸 때마다 쌓이고(최대 5), 다음 근접 공격에 모두 소모됨.
	//직전에 쓴 것과 다른 유물을 쓰면 2개가 쌓임
	public static class RelicResonance extends Buff {
		{ type = buffType.POSITIVE; }
		public int stacks = 0;
		private int left = 0;
		private String lastArtifact = null;

		public static final int MAX = 5;

		public static int duration( Hero hero ){
			return 20 + 10*hero.pointsInTalent(LINGERING_RESONANCE);
		}

		public void gain( Hero hero, Class<?> artifact ){
			int n = 1;
			if (artifact != null){
				if (lastArtifact != null && !lastArtifact.equals(artifact.getName())) n = 2;
				lastArtifact = artifact.getName();
			}
			stacks = Math.min(MAX, stacks + n);
			left = duration(hero);
			if (hero.sprite != null && n == 2){
				hero.sprite.emitter().burst(Speck.factory(Speck.LIGHT), 3);
			}
		}

		@Override
		public boolean act() {
			left--;
			if (left <= 0 || stacks <= 0) detach();
			spend(TICK);
			return true;
		}

		public int icon() { return BuffIndicator.UPGRADE; }
		public void tintIcon(Image icon) { icon.hardlight(0.3f, 0.9f, 0.85f); }
		public String iconTextDisplay() { return Integer.toString(stacks); }
		public String desc() { return Messages.get(this, "desc", stacks, 12*stacks, left, burstThreshold(Dungeon.hero)); }

		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put("stacks", stacks);
			bundle.put("left", left);
			if (lastArtifact != null) bundle.put("last", lastArtifact);
		}

		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			stacks = bundle.getInt("stacks");
			left = bundle.getInt("left");
			lastArtifact = bundle.contains("last") ? bundle.getString("last") : null;
		}
	}

	//공명술사: 공명 파동이 터지는 데 필요한 공명 (5, 공명 폭발 특성으로 4/3/2)
	public static int burstThreshold( Hero hero ){
		return RelicResonance.MAX - hero.pointsInTalent(RESONANT_BURST);
	}

	//보관인: 보호막이 피해를 막아 낼 때. 막은 피해 3마다 유물이 1턴 분량 충전되고,
	//되받아치는 보호막 특성이 있으면 막은 피해의 일부를 가까운 공격자에게 돌려줌
	public static void onShieldAbsorb( Hero hero, int absorbed, Object src ){
		if (absorbed <= 0 || hero.subClass != HeroSubClass.CURATOR) return;
		chargeArtifacts(hero, absorbed / 3f);
		if (hero.hasTalent(REFLECTIVE_WARD) && src instanceof Char && ((Char) src).isAlive()
				&& Dungeon.level.adjacent(hero.pos, ((Char) src).pos)){
			int back = Math.max(1, Math.round(absorbed * 0.15f * hero.pointsInTalent(REFLECTIVE_WARD)));
			((Char) src).damage(back, hero);
			if (((Char) src).sprite != null) ((Char) src).sprite.flash();
		}
	}

	public static void onArtifactUsed( Hero hero ){
		//---- 모드: 유물수집가 ----
		if (hero.hasTalent(RELIC_RESONANCE)){
			Buff.affect(hero, RelicResonanceTracker.class, 5f);
		}
		int ward = 0;
		if (hero.hasTalent(RELIC_WARD)){
			ward += 1 + 2*hero.pointsInTalent(RELIC_WARD);   //3/5
		}
		if (hero.subClass == HeroSubClass.CURATOR){
			ward += 2 + hero.lvl/5 + 2*hero.pointsInTalent(WARDING_RELICS);
		}
		if (ward > 0){
			Buff.affect(hero, Barrier.class).setShield(ward);
		}
		if (hero.hasTalent(QUICK_HANDS) && hero.buff(QuickHandsCooldown.class) == null){
			Buff.affect(hero, Haste.class, 1 + hero.pointsInTalent(QUICK_HANDS));   //2/3턴
			Buff.affect(hero, QuickHandsCooldown.class, 20f);
		}
		//---------------------------

		if (hero.hasTalent(ENHANCED_RINGS)){
			Buff.prolong(hero, EnhancedRings.class, 3f*hero.pointsInTalent(ENHANCED_RINGS));
		}

		if (Dungeon.hero.heroClass != HeroClass.CLERIC
				&& Dungeon.hero.hasTalent(Talent.DIVINE_SENSE)){
			Buff.prolong(Dungeon.hero, DivineSense.DivineSenseTracker.class, Dungeon.hero.cooldown()+1);
		}

		// 10/20/30%
		if (Dungeon.hero.heroClass != HeroClass.CLERIC
				&& Dungeon.hero.hasTalent(Talent.CLEANSE)
				&& Random.Int(10) < Dungeon.hero.pointsInTalent(Talent.CLEANSE)){
			boolean removed = false;
			for (Buff b : Dungeon.hero.buffs()) {
				if (b.type == Buff.buffType.NEGATIVE
						&& !(b instanceof LostInventory)) {
					b.detach();
					removed = true;
				}
			}
			if (removed && Dungeon.hero.sprite != null) {
				new Flare( 6, 32 ).color(0xFF4CD2, true).show( Dungeon.hero.sprite, 2f );
			}
		}
	}

	public static void onItemEquipped( Hero hero, Item item ){
		boolean identify = weaponSense(hero, item);
		if (hero.pointsInTalent(VETERANS_INTUITION) == 2 && item instanceof Armor){
			identify = true;
		}
		if (hero.hasTalent(THIEFS_INTUITION) && item instanceof Ring){
			if (hero.pointsInTalent(THIEFS_INTUITION) == 2){
				identify = true;
			}
			((Ring) item).setKnown();
		}
		if (hero.pointsInTalent(ADVENTURERS_INTUITION) == 2 && item instanceof Weapon){
			identify = true;
		}

		if (identify) {
			if (ShardOfOblivion.passiveIDDisabled()) {
				if (item instanceof Weapon){
					((Weapon) item).setIDReady();
				} else if (item instanceof Armor){
					((Armor) item).setIDReady();
				} else if (item instanceof Ring){
					((Ring) item).setIDReady();
				}
			} else {
				item.identify();
			}
		}
	}

	//무기 감식: 근접 무기(+1), 갑옷(+2)을 들거나 줍는 즉시 감정
	private static boolean weaponSense( Hero hero, Item item ){
		int pts = hero.pointsInTalent(WEAPON_SENSE);
		if (pts <= 0) return false;
		if (item instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon) return true;
		return pts >= 2 && item instanceof Armor;
	}

	public static void onItemCollected( Hero hero, Item item ){
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onItemCollected( hero, item );   //모드: 도박사 꾼의 눈썰미
		if (weaponSense(hero, item) && !item.isIdentified()){
			if (ShardOfOblivion.passiveIDDisabled()){
				if (item instanceof Weapon) ((Weapon) item).setIDReady();
				else if (item instanceof Armor) ((Armor) item).setIDReady();
			} else {
				item.identify();
			}
		}
		if (hero.hasTalent(COLLECTORS_INTUITION) && item instanceof Artifact){
			item.cursedKnown = true;
			if (hero.pointsInTalent(COLLECTORS_INTUITION) == 2) item.identify();
		}
		if (hero.pointsInTalent(THIEFS_INTUITION) == 2){
			if (item instanceof Ring) ((Ring) item).setKnown();
		}
	}

	public static int onAttackProc( Hero hero, Char enemy, int dmg ){
		//모드: 도박사 허세 · 연승
		dmg = com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onAttackProc( hero, dmg );
		dmg = com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CoinFlip.onAttackProc( hero, enemy, dmg );   //모드: 운명의 동전 버프
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.onAttack( hero, enemy );   //모드: 마스터 냉정한 응수

		//---- 모드: 마법 기사 ----
		if (!(hero.belongings.attackingWeapon() instanceof MissileWeapon)){
			EtherCharge charge = hero.buff(EtherCharge.class);
			if (charge != null){
				//마력이 실린 공격: 점토 티어에 따라 2~5 ~ 6~13 추가 피해
				int t = com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay.maxTier(hero);
				dmg += Random.NormalIntRange(1 + t, 3 + 2*t);
				charge.use();
				if (enemy.sprite != null) enemy.sprite.emitter().burst( Speck.factory(Speck.LIGHT), 4 );
			}
		}
		//---------------------------

		//---- 모드: 유물수집가 ----
		if (hero.hasTalent(RELIC_RESONANCE) && hero.buff(RelicResonanceTracker.class) != null){
			dmg += 1 + hero.pointsInTalent(RELIC_RESONANCE);   //+2/+3
			hero.buff(RelicResonanceTracker.class).detach();
		}
		if (hero.hasTalent(COLLECTORS_PRIDE)){
			//지닌 유물 하나당 2/4/6% (최대 5개)
			int count = 0;
			for (Item i : hero.belongings){
				if (i instanceof Artifact) count++;
			}
			dmg = Math.round(dmg * (1f + 0.02f * hero.pointsInTalent(COLLECTORS_PRIDE) * Math.min(5, count)));
		}
		RelicResonance res = hero.buff(RelicResonance.class);
		if (res != null && res.stacks > 0 && Dungeon.level.adjacent(hero.pos, enemy.pos)){
			int used = res.stacks;
			dmg = Math.round(dmg * (1f + 0.12f * used));
			//공명 파동: 대상 주변의 다른 적에게 피해의 절반
			if (used >= burstThreshold(hero)){
				int splash = Math.max(1, Math.round(dmg * 0.5f));
				for (int n : PathFinder.NEIGHBOURS8){
					Char ch = Actor.findChar(enemy.pos + n);
					if (ch != null && ch != hero && ch.alignment == Char.Alignment.ENEMY){
						ch.damage(splash, res);
						if (ch.sprite != null) ch.sprite.flash();
					}
				}
				if (enemy.sprite != null){
					new Flare( 6, 28 ).color(0x50E0D0, true).show( enemy.sprite, 1.2f );
				}
			}
			if (hero.hasTalent(CHARGED_STRIKES)){
				//터뜨린 공명 하나당 0.5/1/1.5턴 분량
				chargeArtifacts(hero, used * 0.5f * hero.pointsInTalent(CHARGED_STRIKES));
			}
			if (hero.hasTalent(LINGERING_RESONANCE) && Random.Int(3) < hero.pointsInTalent(LINGERING_RESONANCE)){
				res.stacks = 1;
			} else {
				res.detach();
			}
		}
		//---------------------------

		if (hero.hasTalent(Talent.PROVOKED_ANGER)
			&& hero.buff(ProvokedAngerTracker.class) != null){
			dmg += 1 + 2*hero.pointsInTalent(Talent.PROVOKED_ANGER);
			hero.buff(ProvokedAngerTracker.class).detach();
		}

		if (hero.hasTalent(Talent.LINGERING_MAGIC)
				&& hero.buff(LingeringMagicTracker.class) != null){
			dmg += Random.IntRange(hero.pointsInTalent(Talent.LINGERING_MAGIC) , 2);
			hero.buff(LingeringMagicTracker.class).detach();
		}

		if (hero.hasTalent(Talent.SUCKER_PUNCH)
				&& enemy instanceof Mob && ((Mob) enemy).surprisedBy(hero)
				&& enemy.buff(SuckerPunchTracker.class) == null){
			dmg += Random.IntRange(hero.pointsInTalent(Talent.SUCKER_PUNCH) , 2);
			Buff.affect(enemy, SuckerPunchTracker.class);
		}

		if (hero.hasTalent(Talent.FOLLOWUP_STRIKE) && enemy.isAlive() && enemy.alignment == Char.Alignment.ENEMY) {
			if (hero.belongings.attackingWeapon() instanceof MissileWeapon) {
				Buff.prolong(hero, FollowupStrikeTracker.class, 5f).object = enemy.id();
			} else if (hero.buff(FollowupStrikeTracker.class) != null
					&& hero.buff(FollowupStrikeTracker.class).object == enemy.id()){
				dmg += 1 + hero.pointsInTalent(FOLLOWUP_STRIKE);
				hero.buff(FollowupStrikeTracker.class).detach();
			}
		}

		if (hero.buff(Talent.SpiritBladesTracker.class) != null
				&& Random.Int(10) < 3*hero.pointsInTalent(Talent.SPIRIT_BLADES)){
			SpiritBow bow = hero.belongings.getItem(SpiritBow.class);
			if (bow != null) dmg = bow.proc( hero, enemy, dmg );
			hero.buff(Talent.SpiritBladesTracker.class).detach();
		}

		if (hero.hasTalent(PATIENT_STRIKE)){
			if (hero.buff(PatientStrikeTracker.class) != null
					&& !(hero.belongings.attackingWeapon() instanceof MissileWeapon)){
				hero.buff(PatientStrikeTracker.class).detach();
				dmg += Random.IntRange(hero.pointsInTalent(Talent.PATIENT_STRIKE), 2);
			}
		}

		if (hero.hasTalent(DEADLY_FOLLOWUP) && enemy.alignment == Char.Alignment.ENEMY) {
			if (hero.belongings.attackingWeapon() instanceof MissileWeapon) {
				if (!(hero.belongings.attackingWeapon() instanceof SpiritBow.SpiritArrow)) {
					Buff.prolong(hero, DeadlyFollowupTracker.class, 5f).object = enemy.id();
				}
			} else if (hero.buff(DeadlyFollowupTracker.class) != null
					&& hero.buff(DeadlyFollowupTracker.class).object == enemy.id()){
				dmg = Math.round(dmg * (1.0f + .1f*hero.pointsInTalent(DEADLY_FOLLOWUP)));
			}
		}

		return dmg;
	}

	public static class ProvokedAngerTracker extends FlavourBuff{
		{ type = Buff.buffType.POSITIVE; }
		public int icon() { return BuffIndicator.WEAPON; }
		public void tintIcon(Image icon) { icon.hardlight(1.43f, 1.43f, 1.43f); }
		public float iconFadePercent() { return Math.max(0, 1f - (visualcooldown() / 5)); }
	}
	public static class LingeringMagicTracker extends FlavourBuff{
		{ type = Buff.buffType.POSITIVE; }
		public int icon() { return BuffIndicator.WEAPON; }
		public void tintIcon(Image icon) { icon.hardlight(1.43f, 1.43f, 0f); }
		public float iconFadePercent() { return Math.max(0, 1f - (visualcooldown() / 5)); }
	}
	public static class SuckerPunchTracker extends Buff{};
	public static class FollowupStrikeTracker extends FlavourBuff{
		public int object;
		{ type = Buff.buffType.POSITIVE; }
		public int icon() { return BuffIndicator.INVERT_MARK; }
		public void tintIcon(Image icon) { icon.hardlight(0f, 0.75f, 1f); }
		public float iconFadePercent() { return Math.max(0, 1f - (visualcooldown() / 5)); }
		private static final String OBJECT    = "object";
		@Override
		public void storeInBundle(Bundle bundle) {
			super.storeInBundle(bundle);
			bundle.put(OBJECT, object);
		}
		@Override
		public void restoreFromBundle(Bundle bundle) {
			super.restoreFromBundle(bundle);
			object = bundle.getInt(OBJECT);
		}
	};

	public static final int MAX_TALENT_TIERS = 4;

	//모드: 어나더 캐릭터의 특성 (영웅에서 부를 때는 그 영웅을, 영웅 정보 창에서는 고른 모습을 따름)
	//모드: 소환사 특성 중 테이머 특성과 효과가 같은 것 — 테이머 특성을 묻는 곳에서 소환사 특성 점수를 씀
	private static final java.util.EnumMap<Talent, Talent> SUMMONER_ALIAS = new java.util.EnumMap<>(Talent.class);
	static {
		SUMMONER_ALIAS.put(TAMERS_MEAL, SUMMONERS_SNACK);
		SUMMONER_ALIAS.put(PACK_TACTICS, ASTRAL_LINK);
		SUMMONER_ALIAS.put(BOND_GUARD, WARD_SIGIL);
		SUMMONER_ALIAS.put(SHARED_GROWTH, ASTRAL_GROWTH);
		SUMMONER_ALIAS.put(DRILL_MASTER, SUMMON_DRILL);
		SUMMONER_ALIAS.put(HARDY_PARTNERS, ETHER_BODY);
		SUMMONER_ALIAS.put(QUICK_REST, RESONANT_REST);
		SUMMONER_ALIAS.put(FERAL_POWER, AWAKENED_BOND);
	}
	public static Talent summonerAlias( Talent t ){
		return SUMMONER_ALIAS.get( t );
	}

	private static Boolean anotherOverride = null;

	private static boolean another( HeroClass cls ){
		if (anotherOverride != null) return anotherOverride && com.shatteredpixel.shatteredpixeldungeon.AnotherMode.supported( cls );
		return com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother( cls );
	}

	public static void initClassTalents( Hero hero ){
		anotherOverride = hero.another;
		try {
			initClassTalents( hero.heroClass, hero.talents, hero.metamorphedTalents );
		} finally {
			anotherOverride = null;
		}
	}

	public static void initClassTalents( HeroClass cls, ArrayList<LinkedHashMap<Talent, Integer>> talents){
		initClassTalents( cls, talents, new LinkedHashMap<>());
	}

	public static void initClassTalents( HeroClass cls, ArrayList<LinkedHashMap<Talent, Integer>> talents, LinkedHashMap<Talent, Talent> replacements ){
		while (talents.size() < MAX_TALENT_TIERS){
			talents.add(new LinkedHashMap<>());
		}

		ArrayList<Talent> tierTalents = new ArrayList<>();

		//tier 1
		switch (cls){
			case WARRIOR: default:
				if (cls == HeroClass.WARRIOR && another( cls )) Collections.addAll(tierTalents, FIELD_MEAL, SEAL_OATH, OPENING_BLOW, FIRM_STANCE);
				else Collections.addAll(tierTalents, HEARTY_MEAL, VETERANS_INTUITION, PROVOKED_ANGER, IRON_WILL);
				break;
			case MAGE:
				if (another( cls )) Collections.addAll(tierTalents, MANA_FEAST, TERSE_FORMULA, MANA_RECLAIM, THICK_FILM);
				else Collections.addAll(tierTalents, EMPOWERING_MEAL, SCHOLARS_INTUITION, LINGERING_MAGIC, BACKUP_BARRIER);
				break;
			case ROGUE:
				Collections.addAll(tierTalents, CACHED_RATIONS, THIEFS_INTUITION, SUCKER_PUNCH, PROTECTIVE_SHADOWS);
				break;
			case GAMBLER:
				if (another( cls )) Collections.addAll(tierTalents, GILDED_FEAST, HOUSE_EYE, CRACKED_ARCANA, COLD_COUNTER);
				else Collections.addAll(tierTalents, LUCKY_MEAL, GAMBLERS_EYE, OPENING_HAND, GAMBLER_BLUFF);
				break;
			case HUNTRESS:
				Collections.addAll(tierTalents, NATURES_BOUNTY, SURVIVALISTS_INTUITION, FOLLOWUP_STRIKE, NATURES_AID);
				break;
			case DUELIST:
				Collections.addAll(tierTalents, STRENGTHENING_MEAL, ADVENTURERS_INTUITION, PATIENT_STRIKE, AGGRESSIVE_BARRIER);
				break;
			case CLERIC:
				Collections.addAll(tierTalents, SATIATED_SPELLS, HOLY_INTUITION, SEARING_LIGHT, SHIELD_OF_LIGHT);
				break;
			case COLLECTOR:
				Collections.addAll(tierTalents, COLLECTORS_MEAL, COLLECTORS_INTUITION, RELIC_RESONANCE, RELIC_WARD);
				break;
			case VAMPIRE:
				Collections.addAll(tierTalents, SANGUINE_MEAL, SHARP_FANGS, ENTHRALLING_GAZE, BAT_SWARM);
				break;
			case ELEMENTALIST:
				Collections.addAll(tierTalents, SPIRITED_MEAL, SPIRIT_INTUITION, CATALYST_SENSE, SPIRIT_WARD);
				break;
			case MAGIC_KNIGHT:
				Collections.addAll(tierTalents, ETHER_MEAL, WEAPON_SENSE, DEFT_HANDS, ETHER_VEIL);
				break;
			case TAMER:
				if (another( cls )) Collections.addAll(tierTalents, SUMMONERS_SNACK, ARCANE_INK, ASTRAL_LINK, WARD_SIGIL);
				else Collections.addAll(tierTalents, TAMERS_MEAL, CAPTURE_SENSE, PACK_TACTICS, BOND_GUARD);
				break;
		}
		for (Talent talent : tierTalents){
			if (replacements.containsKey(talent)){
				talent = replacements.get(talent);
			}
			talents.get(0).put(talent, 0);
		}
		tierTalents.clear();

		//tier 2
		switch (cls){
			case WARRIOR: default:
				if (cls == HeroClass.WARRIOR && another( cls )) Collections.addAll(tierTalents, ANSWERING_BLADE, QUICK_STANCE, BATTLE_BREATH, HEAVY_TRAINING, KEEN_FOCUS);
				else Collections.addAll(tierTalents, IRON_STOMACH, LIQUID_WILLPOWER, RUNIC_TRANSFERENCE, LETHAL_MOMENTUM, IMPROVISED_PROJECTILES);
				break;
			case MAGE:
				if (another( cls )) Collections.addAll(tierTalents, WIDE_VESSEL, BLINK_KNACK, DEEP_GASH, STILL_MIND, TWIN_MISSILE);
				else Collections.addAll(tierTalents, ENERGIZING_MEAL, INSCRIBED_POWER, WAND_PRESERVATION, ARCANE_VISION, SHIELD_BATTERY);
				break;
			case ROGUE:
				Collections.addAll(tierTalents, MYSTICAL_MEAL, INSCRIBED_STEALTH, WIDE_SEARCH, SILENT_STEPS, ROGUES_FORESIGHT);
				break;
			case GAMBLER:
				if (another( cls )) Collections.addAll(tierTalents, OTHERWORLD_RESONANCE, CHIP_INTEREST, RESHUFFLE, WINNERS_GRACE, BREAKTHROUGH_ART);
				else Collections.addAll(tierTalents, TOAST, RAISE_STAKES, SLEIGHT_OF_HAND, HOUSE_EDGE, SPARE_CARDS);
				break;
			case HUNTRESS:
				Collections.addAll(tierTalents, INVIGORATING_MEAL, LIQUID_NATURE, REJUVENATING_STEPS, HEIGHTENED_SENSES, DURABLE_PROJECTILES);
				break;
			case DUELIST:
				Collections.addAll(tierTalents, FOCUSED_MEAL, LIQUID_AGILITY, WEAPON_RECHARGING, LETHAL_HASTE, SWIFT_EQUIP);
				break;
			case CLERIC:
				Collections.addAll(tierTalents, ENLIGHTENING_MEAL, RECALL_INSCRIPTION, SUNRAY, DIVINE_SENSE, BLESS);
				break;
			case COLLECTOR:
				Collections.addAll(tierTalents, ALCHEMISTS_MEAL, INSCRIBED_RELICS, CHARGE_CYCLE, EMERGENCY_CHARGE, QUICK_HANDS);
				break;
			case VAMPIRE:
				Collections.addAll(tierTalents, BLOOD_THIRST, MIST_BODY, BLOOD_LANCE, CRIMSON_VEIL, DREADFUL_EYES);
				break;
			case ELEMENTALIST:
				Collections.addAll(tierTalents, SPIRIT_FEAST, ELEMENTAL_RESONANCE, INSCRIBED_SPIRITS, SPIRIT_RESONANCE, SPIRIT_RELEASE);
				break;
			case MAGIC_KNIGHT:
				Collections.addAll(tierTalents, WEAPON_ABSORB, SPELL_CONDENSE, FORM_ADAPTATION, GLOWING_CLAY, CLAY_RIPOSTE);
				break;
			case TAMER:
				if (another( cls )) Collections.addAll(tierTalents, ASTRAL_GROWTH, SUMMON_DRILL, ETHER_BODY, RESONANT_REST, STAR_ALIGNMENT);
				else Collections.addAll(tierTalents, SHARED_GROWTH, DRILL_MASTER, HARDY_PARTNERS, QUICK_REST, WEAKENED_CAPTURE);
				break;
		}
		for (Talent talent : tierTalents){
			if (replacements.containsKey(talent)){
				talent = replacements.get(talent);
			}
			talents.get(1).put(talent, 0);
		}
		tierTalents.clear();

		//tier 3
		switch (cls){
			case WARRIOR: default:
				if (cls == HeroClass.WARRIOR && another( cls )) Collections.addAll(tierTalents, INDOMITABLE, COMMANDING_PRESENCE);
				else Collections.addAll(tierTalents, HOLD_FAST, STRONGMAN);
				break;
			case MAGE:
				if (another( cls )) Collections.addAll(tierTalents, MANA_OVERLOAD, MANA_SHUNT);
				else Collections.addAll(tierTalents, DESPERATE_POWER, ALLY_WARP);
				break;
			case ROGUE:
				Collections.addAll(tierTalents, ENHANCED_RINGS, LIGHT_CLOAK);
				break;
			case GAMBLER:
				if (another( cls )) Collections.addAll(tierTalents, DEFY_FATE, HOUSE_MASTER);
				else Collections.addAll(tierTalents, ALL_IN, WINNING_STREAK);
				break;
			case HUNTRESS:
				Collections.addAll(tierTalents, POINT_BLANK, SEER_SHOT);
				break;
			case DUELIST:
				Collections.addAll(tierTalents, PRECISE_ASSAULT, DEADLY_FOLLOWUP);
				break;
			case CLERIC:
				Collections.addAll(tierTalents, CLEANSE, LIGHT_READING);
				break;
			case COLLECTOR:
				Collections.addAll(tierTalents, OVERCHARGE, COLLECTORS_PRIDE);
				break;
			case VAMPIRE:
				Collections.addAll(tierTalents, DEEP_CUP, BLOOD_NOVA);
				break;
			case ELEMENTALIST:
				Collections.addAll(tierTalents, ELEMENTAL_MASTERY, SPIRIT_BOND);
				break;
			case MAGIC_KNIGHT:
				Collections.addAll(tierTalents, ETHER_TEMPERING, LIGHT_FORM);
				break;
			case TAMER:
				if (another( cls )) Collections.addAll(tierTalents, AWAKENED_BOND, CRYSTAL_ECHO);
				else Collections.addAll(tierTalents, FERAL_POWER, RARE_HUNTER);
				break;
		}
		for (Talent talent : tierTalents){
			if (replacements.containsKey(talent)){
				talent = replacements.get(talent);
			}
			talents.get(2).put(talent, 0);
		}
		tierTalents.clear();

		//tier4
		//TBD
	}

	public static void initSubclassTalents( Hero hero ){
		initSubclassTalents( hero.subClass, hero.talents );
	}

	public static void initSubclassTalents( HeroSubClass cls, ArrayList<LinkedHashMap<Talent, Integer>> talents ){
		if (cls == HeroSubClass.NONE) return;

		while (talents.size() < MAX_TALENT_TIERS){
			talents.add(new LinkedHashMap<>());
		}

		ArrayList<Talent> tierTalents = new ArrayList<>();

		//tier 3
		switch (cls){
			case BERSERKER: default:
				Collections.addAll(tierTalents, ENDLESS_RAGE, DEATHLESS_FURY, ENRAGED_CATALYST);
				break;
			case GLADIATOR:
				Collections.addAll(tierTalents, CLEAVE, LETHAL_DEFENSE, ENHANCED_COMBO);
				break;
			case CHANNELER:
				Collections.addAll(tierTalents, RESONANT_BURST, LINGERING_RESONANCE, CHARGED_STRIKES);
				break;
			case CURATOR:
				Collections.addAll(tierTalents, WARDING_RELICS, STEADY_CHARGE, REFLECTIVE_WARD);
				break;
			case TRUE_ANCESTOR:
				Collections.addAll(tierTalents, BLOOD_FRENZY, UNDYING_FLESH, MASS_DRAIN);
				break;
			case BLOOD_LORD:
				Collections.addAll(tierTalents, OVERFLOWING_CUP, TEMPERED_CUP, BLOOD_CHAINS);
				break;
			case SPIRIT_ENCHANTER:
				Collections.addAll(tierTalents, TWIN_HARMONY, SPIRIT_CONDUIT, ANCHORED_SPIRITS);
				break;
			case SPIRIT_CONTRACTOR:
				Collections.addAll(tierTalents, GREATER_VITALITY, SPIRIT_GATE, SPIRIT_LINK);
				break;
			case STARLIGHT_KNIGHT:
				Collections.addAll(tierTalents, ETHER_RESERVOIR, STARLIGHT_FLOW, AFTERGLOW);
				break;
			case FORM_KNIGHT:
				Collections.addAll(tierTalents, FORM_RESONANCE, SHIFTING_STRIKE, ETHER_CIRCULATION);
				break;
			case FLYING_BLADE:
				Collections.addAll(tierTalents, PINNING_THROW, WHIRLING_RECALL, FLASH_RETURN);
				break;
			case PACKMASTER:
				Collections.addAll(tierTalents, LARGER_PACK, PACK_HUNT, PACK_MORALE);
				break;
			case EXPLORER:
				Collections.addAll(tierTalents, BIGGER_BAG, QUICK_REFILL, DOUBLE_DIP);
				break;
			case COMMANDER:
				Collections.addAll(tierTalents, SIGNATURE_DRILL, QUICK_COMMAND, STEADY_GUARD);
				break;
			case FATE_DEALER:
				Collections.addAll(tierTalents, REGULAR_CUSTOMER, CARD_COUNTING, BONUS_CARD);
				break;
			case HIGH_ROLLER:
				Collections.addAll(tierTalents, GOLDEN_TOUCH, BOUNTY, CASHBACK);
				break;
			case CHIP_SHOOTER:
				Collections.addAll(tierTalents, CHANGE_BACK, RICOCHET, DEEP_POCKETS);
				break;
			case THROWER:
				Collections.addAll(tierTalents, RETURNING_GRIP, HEFTY_THROW, ANYTHING_FLIES);
				break;
			case CUTTHROAT:
				Collections.addAll(tierTalents, CLINGING_BLEND, LAYERED_COAT, OPEN_WOUNDS);
				break;
			case WANDWRIGHT:
				Collections.addAll(tierTalents, LAYERED_ORNAMENT, ALTERNATING_CAST, PART_SCAVENGER);
				break;
			//모드: 마도사의 학파는 특성을 함께 씀 / 기사단장의 검술 셋
			case FIRE_SCHOOL: case ICE_SCHOOL: case STORM_SCHOOL: case EARTH_SCHOOL: case STEEL_SCHOOL: case WIND_SCHOOL: case STAR_SCHOOL: case ECLIPSE_SCHOOL: case WATER_SCHOOL: case MOON_SCHOOL: case SUN_SCHOOL: case BATTLE_MAGE:
				Collections.addAll(tierTalents, SCHOOL_MASTERY, DEFT_CASTING, SCHOOL_ESSENCE);
				break;
			case SOUTH_SWIFT:
				Collections.addAll(tierTalents, FLURRY_PEAK, DIVE_IN, WIND_CUT);
				break;
			case EAST_IAI:
				Collections.addAll(tierTalents, DEEP_SHEATH, LINGERING_MIND, STILL_BLADE);
				break;
			case ROYAL_GUARD:
				Collections.addAll(tierTalents, BULWARK_OATH, ROYAL_SHIELD, STERN_JUDGMENT);
				break;
			case TWIN_BLADES:
				Collections.addAll(tierTalents, TWIN_TUNING, RESONANT_BLADES, RETURNING_BLADE);
				break;
			case HEAVY_BLADE:
				Collections.addAll(tierTalents, CRUSHING_WEIGHT, WIDE_BLADE, MOUNTAIN_ECHO);
				break;
			case SWORD_SAINT:
				Collections.addAll(tierTalents, SAINT_RIPOSTE, LAYERED_VEIL, SWORD_TRUTH);
				break;
			case GRAND_MAGE:
				Collections.addAll(tierTalents, ELEMENT_RESONANCE, SHIFTING_FORMULA, COLLAPSE_MASTERY);
				break;
			case EDGE_GAMBLER:
				Collections.addAll(tierTalents, CLIFF_EDGE, GRAINS_TO_MOUNTAIN, STAR_MAJESTY);
				break;
			case BATTLEMAGE:
				Collections.addAll(tierTalents, EMPOWERED_STRIKE, MYSTICAL_CHARGE, EXCESS_CHARGE);
				break;
			case WARLOCK:
				Collections.addAll(tierTalents, SOUL_EATER, SOUL_SIPHON, NECROMANCERS_MINIONS);
				break;
			case ASSASSIN:
				Collections.addAll(tierTalents, ENHANCED_LETHALITY, ASSASSINS_REACH, BOUNTY_HUNTER);
				break;
			case FREERUNNER:
				Collections.addAll(tierTalents, EVASIVE_ARMOR, PROJECTILE_MOMENTUM, SPEEDY_STEALTH);
				break;
			case SNIPER:
				Collections.addAll(tierTalents, FARSIGHT, SHARED_ENCHANTMENT, SHARED_UPGRADES);
				break;
			case WARDEN:
				Collections.addAll(tierTalents, DURABLE_TIPS, BARKSKIN, SHIELDING_DEW);
				break;
			case CHAMPION:
				Collections.addAll(tierTalents, VARIED_CHARGE, TWIN_UPGRADES, COMBINED_LETHALITY);
				break;
			case MONK:
				Collections.addAll(tierTalents, UNENCUMBERED_SPIRIT, MONASTIC_VIGOR, COMBINED_ENERGY);
				break;
			case PRIEST:
				Collections.addAll(tierTalents, HOLY_LANCE, HALLOWED_GROUND, MNEMONIC_PRAYER);
				break;
			case PALADIN:
				Collections.addAll(tierTalents, LAY_ON_HANDS, AURA_OF_PROTECTION, WALL_OF_LIGHT);
				break;
		}
		for (Talent talent : tierTalents){
			talents.get(2).put(talent, 0);
		}
		tierTalents.clear();

	}

	public static void initArmorTalents( Hero hero ){
		initArmorTalents( hero.armorAbility, hero.talents);
	}

	public static void initArmorTalents(ArmorAbility abil, ArrayList<LinkedHashMap<Talent, Integer>> talents ){
		if (abil == null) return;

		while (talents.size() < MAX_TALENT_TIERS){
			talents.add(new LinkedHashMap<>());
		}

		for (Talent t : abil.talents()){
			talents.get(3).put(t, 0);
		}
	}

	private static final String TALENT_TIER = "talents_tier_";

	public static void storeTalentsInBundle( Bundle bundle, Hero hero ){
		for (int i = 0; i < MAX_TALENT_TIERS; i++){
			LinkedHashMap<Talent, Integer> tier = hero.talents.get(i);
			Bundle tierBundle = new Bundle();

			for (Talent talent : tier.keySet()){
				if (tier.get(talent) > 0){
					tierBundle.put(talent.name(), tier.get(talent));
				}
				if (tierBundle.contains(talent.name())){
					tier.put(talent, Math.min(tierBundle.getInt(talent.name()), talent.maxPoints()));
				}
			}
			bundle.put(TALENT_TIER+(i+1), tierBundle);
		}

		Bundle replacementsBundle = new Bundle();
		for (Talent t : hero.metamorphedTalents.keySet()){
			replacementsBundle.put(t.name(), hero.metamorphedTalents.get(t));
		}
		bundle.put("replacements", replacementsBundle);
	}

	private static final HashSet<String> removedTalents = new HashSet<>();
	static{
		//nothing atm
	}

	private static final HashMap<String, String> renamedTalents = new HashMap<>();
	static{
		//모드: 도박사 갑옷 기술이 룰렛에서 동전으로 바뀜
		renamedTalents.put("LOADED_WHEEL", "LOADED_COIN");
	}

	public static void restoreTalentsFromBundle( Bundle bundle, Hero hero ){
		if (bundle.contains("replacements")){
			Bundle replacements = bundle.getBundle("replacements");
			for (String key : replacements.getKeys()){
				String value = replacements.getString(key);
				if (renamedTalents.containsKey(key)) key = renamedTalents.get(key);
				if (renamedTalents.containsKey(value)) value = renamedTalents.get(value);
				if (!removedTalents.contains(key) && !removedTalents.contains(value)){
					try {
						hero.metamorphedTalents.put(Talent.valueOf(key), Talent.valueOf(value));
					} catch (Exception e) {
						ShatteredPixelDungeon.reportException(e);
					}
				}
			}
		}

		if (hero.heroClass != null)     initClassTalents(hero);
		if (hero.subClass != null)      initSubclassTalents(hero);
		if (hero.armorAbility != null)  initArmorTalents(hero);

		for (int i = 0; i < MAX_TALENT_TIERS; i++){
			LinkedHashMap<Talent, Integer> tier = hero.talents.get(i);
			Bundle tierBundle = bundle.contains(TALENT_TIER+(i+1)) ? bundle.getBundle(TALENT_TIER+(i+1)) : null;

			if (tierBundle != null){
				for (String tName : tierBundle.getKeys()){
					int points = tierBundle.getInt(tName);
					if (renamedTalents.containsKey(tName)) tName = renamedTalents.get(tName);
					if (!removedTalents.contains(tName)) {
						try {
							Talent talent = Talent.valueOf(tName);
							if (tier.containsKey(talent)) {
								tier.put(talent, Math.min(points, talent.maxPoints()));
							}
						} catch (Exception e) {
							ShatteredPixelDungeon.reportException(e);
						}
					}
				}
			}
		}
	}

}
