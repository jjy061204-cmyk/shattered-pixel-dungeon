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

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.GuidingLight;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.KindofMisc;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.levels.VaultLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class Artifact extends KindofMisc {

	protected Buff passiveBuff;
	protected Buff activeBuff;

	//level is used internally to track upgrades to artifacts, size/logic varies per artifact.
	//already inherited from item superclass
	//exp is used to count progress towards levels for some artifacts
	protected int exp = 0;
	//levelCap is the artifact's maximum level
	protected int levelCap = 0;

	//the current artifact charge
	protected int charge = 0;
	//the build towards next charge, usually rolls over at 1.
	//better to keep charge as an int and use a separate float than casting.
	protected float partialCharge = 0;
	//the maximum charge, varies per artifact, not all artifacts use this.
	protected int chargeCap = 0;

	//used by some artifacts to keep track of duration of effects or cooldowns to use.
	protected int cooldown = 0;

	// ───── 모드: 액체 황금으로 도금한 유물 (12-30, 사용자 요청) ─────
	// 최대 충전량 +50%, 충전 속도 +20%, 유물수집가의 고유 능력 강화 (CollectorBonus.grace).
	// chargeCap은 도금하지 않은 값 그대로이고, 채울 수 있는 만큼을 물을 때는 cap(), 충전 속도는 rate()를 쓸 것
	public static final float GILD_CAP = 1.5f, GILD_RATE = 1.2f;
	public static final String AC_UNGILD = "UNGILD";

	protected LiquidGold gold = null;

	public boolean gilded(){ return gold != null; }

	protected int cap(){ return gilded() ? Math.round( chargeCap * GILD_CAP ) : chargeCap; }

	//비어 있는 충전량. 유물은 많이 비어 있을수록 빨리 차므로, 도금해서 늘어난 만큼은 원래 크기로 줄여서 셈
	// (그대로 빼면 충전 속도가 +20%를 훌쩍 넘고, 에테르 사슬은 나누는 수가 0이 되어 게임이 멈췄음)
	protected float missing(){ return missing( cap() ); }
	protected float missing( int full ){ return Math.max( 0, full - charge ) / (gilded() ? GILD_CAP : 1f); }

	//자연 충전 속도 (에너지의 반지까지 셈)
	public float rate( Char target ){
		return rechargeSpeedMultiplier( target ) * (gilded() ? GILD_RATE : 1f);
	}

	//유물이 폭주를 시작하기 직전 (RelicRage): 불러낸 것을 거두고 담긴 것을 돌려줌
	public void beforeRage( Hero hero ){}

	// ───── 모드: 폭주했거나 식고 있는 유물 (12-30, 사용자 요청: 사라지지 않고 가방에 남아 있되 그동안만 쓸 수 없음) ─────
	// 제자리(가방·장비 칸·퀵슬롯)에 그대로 있지만 효과도 행동도 없음. 남은 턴은 RelicCooling이 셈
	private int rest = 0, restFull = 0;
	private boolean raging = false;   //아직 폭주하는 중 (식는 시간은 폭주가 끝난 뒤부터 셈)

	public boolean resting(){ return rest > 0; }
	public boolean raging(){ return rest > 0 && raging; }

	public static boolean resting( Item item ){ return item instanceof Artifact && ((Artifact) item).resting(); }

	//다시 쓸 수 있을 때까지 남은 턴 (폭주하는 턴까지 함께)
	public int restLeft(){
		return rest + (raging ? com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicRage.leftOf( Dungeon.hero ) : 0);
	}

	public float restFade(){ return restFull <= 0 ? 0 : (restFull - rest) / (float) restFull; }

	//폭주 시작: 제자리에 둔 채로 잠재움
	public void laySleep( Hero hero, int turns ){
		int slot = Dungeon.quickslot.getSlot( this );
		boolean first = hero.belongings.artifact == this, second = hero.belongings.misc == this;
		//장비 칸에서 뺐다가 그 자리에 도로 넣음 (켜 둔 효과를 저마다의 방법으로 끄게)
		if (first || second){
			doUnequip( hero, false, false );
			if (first)  hero.belongings.artifact = this;
			else        hero.belongings.misc = this;
		}
		if (passiveBuff != null){
			if (passiveBuff.target != null) passiveBuff.detach();
			passiveBuff = null;
		}
		if (slot != -1) Dungeon.quickslot.setSlot( slot, this );
		rest = restFull = Math.max( 1, turns );
		raging = true;
		updateQuickslot();
	}

	@Override
	public boolean doPickUp( Hero hero, int pos ){
		if (resting()) com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicCooling.tend( hero );
		return super.doPickUp( hero, pos );
	}

	public void endRage(){
		raging = false;
		updateQuickslot();
	}

	//한 턴 식음. 돌려줌: 이번에 다 식었는지
	public boolean coolDown( Hero hero ){
		if (rest <= 0) return false;
		raging = false;
		rest--;
		updateQuickslot();
		if (rest > 0) return false;
		if (isEquipped( hero )) activate( hero );
		else if (this instanceof CloakOfShadows && hero.hasTalent( Talent.LIGHT_CLOAK ) || this instanceof HolyTome && hero.hasTalent( Talent.LIGHT_READING )) activate( hero );
		return true;
	}

	//예전 저장: 버프가 들고 있던 유물
	public void restFor( int turns ){
		rest = restFull = Math.max( 1, turns );
		raging = false;
	}

	public void gild( LiquidGold g ){
		gold = g;
		updateQuickslot();
	}

	//도금을 벗겨 냄. 돌려줌: 벗겨 낸 액체 황금 (없으면 null)
	public LiquidGold ungild(){
		LiquidGold g = gold;
		gold = null;
		if (g != null && chargeCap > 0 && charge > chargeCap) charge = chargeCap;
		updateQuickslot();
		return g;
	}

	//유물이 없어지거나 다른 것으로 바뀔 때: 액체 황금은 영웅에게 돌아옴
	public void rescueGold(){
		LiquidGold g = ungild();
		if (g != null) g.giveBack( Dungeon.hero );
	}

	@Override
	public int image(){ return gilt( super.image() ); }

	//도금한 유물의 그림 (sprites/items_gilt.png)
	protected int gilt( int look ){ return gilded() ? com.shatteredpixel.shatteredpixeldungeon.sprites.GiltSheet.of( look ) : look; }

	@Override
	public java.util.ArrayList<String> actions( Hero hero ){
		java.util.ArrayList<String> actions = super.actions( hero );
		if (gilded()) actions.add( AC_UNGILD );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ){
		return action.equals( AC_UNGILD ) ? Messages.get( LiquidGold.class, "ac_ungild" ) : super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_UNGILD ) && gilded() && hero.ready) LiquidGold.peel( hero, this );
	}

	@Override
	public boolean doEquip( final Hero hero ) {

		//모드: 폭주했거나 식고 있는 유물
		if (resting()){
			tellResting();
			return false;
		}

		if ((hero.belongings.artifact != null && hero.belongings.artifact.getClass() == this.getClass())
				|| (hero.belongings.misc != null && hero.belongings.misc.getClass() == this.getClass())){

			GLog.w( Messages.get(Artifact.class, "cannot_wear_two") );
			return false;

		} else {

			//standard artifacts cannot be used inside the vault, mainly to prevent exploits with temp vault inventory
			if (Dungeon.level instanceof VaultLevel && !unique){
				GLog.w( Messages.get(Artifact.class, "cannot_wear_vault") );
				return false;
			}

			if (super.doEquip( hero )){

				identify();
				return true;

			} else {

				return false;

			}

		}

	}

	public void activate( Char ch ) {
		if (passiveBuff != null){
			if (passiveBuff.target != null) passiveBuff.detach();
			passiveBuff = null;
		}
		if (resting()) return;   //모드: 다 식으면 coolDown이 다시 켬
		passiveBuff = passiveBuff();
		passiveBuff.attachTo(ch);
	}

	@Override
	public boolean doUnequip( Hero hero, boolean collect, boolean single ) {
		if (super.doUnequip( hero, collect, single )) {

			if (passiveBuff != null) {
				if (passiveBuff.target != null) passiveBuff.detach();
				passiveBuff = null;
			}

			return true;

		} else {

			return false;

		}
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public int visiblyUpgraded() {
		return levelKnown ? Math.round((level()*10)/(float)levelCap): 0;
	}

	@Override
	public int buffedVisiblyUpgraded() {
		return visiblyUpgraded();
	}

	@Override
	public int buffedLvl() {
		//level isn't affected by buffs/debuffs
		return level();
	}

	//transfers upgrades from another artifact, transfer level will equal the displayed level
	public void transferUpgrade(int transferLvl) {
		upgrade(Math.round((transferLvl*levelCap)/10f));
	}

	public void resetForTrinity(int visibleLevel){
		level(Math.round((visibleLevel*levelCap)/10f));
		exp = Integer.MIN_VALUE; //ensures no levelling
		charge = chargeCap;
		cooldown = 0;
	}

	public static void artifactProc(Char target, int artifLevel, int chargesUsed){
		if (Dungeon.hero.subClass == HeroSubClass.PRIEST && target.buff(GuidingLight.Illuminated.class) != null) {
			target.buff(GuidingLight.Illuminated.class).detach();
			target.damage(5+Dungeon.hero.lvl, GuidingLight.INSTANCE);
		}

		if (target.alignment != Char.Alignment.ALLY
				&& Dungeon.hero.heroClass != HeroClass.CLERIC
				&& Dungeon.hero.hasTalent(Talent.SEARING_LIGHT)
				&& Dungeon.hero.buff(Talent.SearingLightCooldown.class) == null){
			Buff.affect(target, GuidingLight.Illuminated.class);
			Buff.affect(Dungeon.hero, Talent.SearingLightCooldown.class, 20f);
		}

		if (target.alignment != Char.Alignment.ALLY
				&& Dungeon.hero.heroClass != HeroClass.CLERIC
				&& Dungeon.hero.hasTalent(Talent.SUNRAY)){
			// 15/25% chance
			if (Random.Int(20) < 1 + 2*Dungeon.hero.pointsInTalent(Talent.SUNRAY)){
				Buff.prolong(target, Blindness.class, 4f);
			}
		}
	}

	@Override
	public String info() {
		//모드: 유물수집가의 고유 효과 안내
		String bonus = com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.info( Dungeon.hero, this );
		String base = baseInfo();
		if (bonus != null) base += "\n\n" + bonus;
		if (gilded()) base += "\n\n" + LiquidGold.note( this );
		if (resting()) base += "\n\n" + Messages.get( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicCooling.class, raging ? "info_raging" : "info", restLeft() );
		return base;
	}

	//모드: 지금 쓸 수 없는 까닭
	public void tellResting(){
		GLog.w( Messages.get( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicCooling.class, raging ? "not_yet_raging" : "not_yet", name(), restLeft() ) );
	}

	private String baseInfo() {
		if (cursed && cursedKnown && !isEquipped( Dungeon.hero )) {
			return super.info() + "\n\n" + Messages.get(Artifact.class, "curse_known");
			
		} else if (!isIdentified() && cursedKnown && !isEquipped( Dungeon.hero)) {
			return super.info() + "\n\n" + Messages.get(Artifact.class, "not_cursed");
			
		} else {
			return super.info();
			
		}
	}

	@Override
	public String status() {
		
		//if the artifact isn't IDed, or is cursed, don't display anything
		if (!isIdentified() || cursed){
			return null;
		}

		//display the current cooldown
		if (cooldown != 0)
			return Messages.format( "%d", cooldown );

		//display as percent
		if (chargeCap == 100)
			return Messages.format( "%d%%", charge );

		//display as #/#
		if (chargeCap > 0)
			return Messages.format( "%d/%d", charge, cap() );

		//if there's no cap -
		//- but there is charge anyway, display that charge
		if (charge != 0)
			return Messages.format( "%d", charge );

		//otherwise, if there's no charge, return null.
		return null;
	}

	@Override
	public Item random() {
		//always +0
		
		//30% chance to be cursed
		if (Random.Float() < 0.3f) {
			cursed = true;
		}
		return this;
	}

	@Override
	public int value() {
		int price = 100;
		if (level() > 0)
			price += 20*visiblyUpgraded();
		if (cursed && cursedKnown) {
			price /= 2;
		}
		if (price < 1) {
			price = 1;
		}
		return price;
	}


	protected ArtifactBuff passiveBuff() {
		return null;
	}

	protected ArtifactBuff activeBuff() {return null; }
	
	public void charge(Hero target, float amount){
		//do nothing by default;
	}

	public static float rechargeSpeedMultiplier(Char target){
		float multiplier = 1f;

		multiplier *= RingOfEnergy.rechargeSpeedMultiplier(target);

		if (target instanceof Hero
				&& ((Hero) target).heroClass != HeroClass.ROGUE
				&& ((Hero) target).hasTalent(Talent.LIGHT_CLOAK)){
			multiplier *= 1f + (0.2f * ((Hero) target).pointsInTalent(Talent.LIGHT_CLOAK)/3f);
		}

		//모드: 유물수집가 - 특성과 보관인 전직
		if (target instanceof Hero){
			Hero h = (Hero) target;
			if (h.hasTalent(Talent.OVERCHARGE)) multiplier *= 1f + 0.1f * h.pointsInTalent(Talent.OVERCHARGE);
			if (h.subClass == com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.CURATOR) multiplier *= 1.15f;
			if (h.hasTalent(Talent.STEADY_CHARGE) && h.shielding() > 0) multiplier *= 1f + 0.1f * h.pointsInTalent(Talent.STEADY_CHARGE);
		}

		return multiplier;
	}

	public class ArtifactBuff extends Buff {

		@Override
		public boolean attachTo( Char target ) {
			if (super.attachTo( target )) {
				//if we're loading in and the hero has partially spent a turn, delay for 1 turn
				if (target instanceof Hero && Dungeon.hero == null && cooldown() == 0 && target.cooldown() > 0) {
					spend(TICK);
				}
				return true;
			}
			return false;
		}

		//모드: 자연 충전 속도와 유물 개방을 함께 셈 (피의 성배의 회복)
		public float healRate() {
			return Artifact.this.rate( target ) * com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.surge();
		}

		public int itemLevel() {
			return level();
		}

		public boolean isCursed() {
			return target.buff(MagicImmune.class) == null && cursed;
		}

		public void charge(Hero target, float amount){
			Artifact.this.charge(target, gilded() ? amount * GILD_RATE : amount);   //모드: 도금한 유물은 더 빨리 찬다
		}

	}
	
	private static final String EXP = "exp";
	private static final String CHARGE = "charge";
	private static final String PARTIALCHARGE = "partialcharge";
	private static final String GOLD = "liquid_gold", REST = "rest", REST_FULL = "rest_full", RAGING = "raging";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle(bundle);
		bundle.put( EXP , exp );
		bundle.put( CHARGE , charge );
		bundle.put( PARTIALCHARGE , partialCharge );
		if (gold != null) bundle.put( GOLD, gold );
		if (rest > 0){
			bundle.put( REST, rest );
			bundle.put( REST_FULL, restFull );
			bundle.put( RAGING, raging );
		}
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle(bundle);
		exp = bundle.getInt( EXP );
		gold = bundle.contains( GOLD ) ? (LiquidGold) bundle.get( GOLD ) : null;
		rest = bundle.getInt( REST );
		restFull = bundle.getInt( REST_FULL );
		raging = bundle.getBoolean( RAGING );
		if (chargeCap > 0)  charge = Math.min( cap(), bundle.getInt( CHARGE ));
		else                charge = bundle.getInt( CHARGE );
		partialCharge = bundle.getFloat( PARTIALCHARGE );
	}
}
