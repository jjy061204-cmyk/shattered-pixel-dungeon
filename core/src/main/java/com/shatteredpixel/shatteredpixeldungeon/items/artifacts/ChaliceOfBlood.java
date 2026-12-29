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

import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.effects.VampireFX;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.HolyWard;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLivingEarth;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Earthroot;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class ChaliceOfBlood extends Artifact {

	{
		image = ItemSpriteSheet.ARTIFACT_CHALICE1;

		levelCap = 10;
	}

	public static final String AC_PRICK = "PRICK";
	//모드: 뱀파이어는 몸을 찌르는 대신 핏빛 성배의 생명력을 바쳐 강화할 수 있음
	public static final String AC_OFFER = "OFFER";
	//모드: 유물수집가의 '생명의 저울' — 가득 고인 피로 적과 체력 비율을 맞바꿈
	public static final String AC_SCALES = "SCALES";
	private int blood = 0;                          //영웅이 잃은 피 (최대 체력만큼 고이면 가득)
	public static final float SCALES_MAX = 0.5f;    //한 번에 되찾을 수 있는 체력 (최대 체력에 대한 비율)
	public static final int SCALES_REACH = 4;

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (isEquipped( hero )
				&& level() < levelCap
				&& !cursed
				&& !hero.isInvulnerable(getClass())
				&& hero.buff(MagicImmune.class) == null)
			actions.add(AC_PRICK);
		if (isEquipped( hero ) && level() < levelCap && !cursed && CrimsonGrail.of( hero ) != null)
			actions.add(AC_OFFER);
		if (CollectorBonus.active( hero, ChaliceOfBlood.class ))
			actions.add(AC_SCALES);
		return actions;
	}

	@Override
	public String defaultAction() {
		return CollectorBonus.active( Dungeon.hero, ChaliceOfBlood.class ) ? AC_SCALES : super.defaultAction();
	}

	@Override
	public String status() {
		if (CollectorBonus.active( Dungeon.hero, ChaliceOfBlood.class ))
			return Messages.format( "%d%%", Math.min( 100, 100 * blood / Math.max( 1, Dungeon.hero.HT ) ) );
		return super.status();
	}

	private int reach(){ return Math.round( SCALES_REACH * CollectorBonus.grace( this ) ); }

	private boolean brimming( Hero hero ){
		return blood >= hero.HT;
	}

	//영웅이 잃은 피를 받음 (Hero.damage)
	public void catchBlood( Hero hero, int amount ){
		if (brimming( hero )) return;
		blood = Math.min( hero.HT, blood + amount );
		if (brimming( hero )) GLog.p( Messages.get(this, "brimming") );
		updateQuickslot();
	}

	private final CellSelector.Listener weigher = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer cell ) {
			if (cell == null) return;
			Hero hero = Dungeon.hero;
			Char ch = Actor.findChar( cell );
			if (!(ch instanceof Mob) || ch.alignment != Char.Alignment.ENEMY || !Dungeon.level.heroFOV[cell]
					|| Dungeon.level.distance( hero.pos, cell ) > reach()){
				GLog.w( Messages.get(ChaliceOfBlood.class, "scales_target", reach()) );
				return;
			}
			if (Char.hasProp( ch, Char.Property.UNDEAD ) || Char.hasProp( ch, Char.Property.INORGANIC )
					|| Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS )){
				GLog.w( Messages.get(ChaliceOfBlood.class, "scales_immune") );
				return;
			}
			float mine = hero.HP / (float) hero.HT, theirs = ch.HP / (float) ch.HT;
			if (theirs <= mine){
				GLog.w( Messages.get(ChaliceOfBlood.class, "scales_loss") );
				return;
			}
			int gain = Math.min( Math.round( theirs * hero.HT ) - hero.HP, Math.round( hero.HT * Math.min( 1f, SCALES_MAX * CollectorBonus.grace( ChaliceOfBlood.this ) ) ) );
			hero.HP = Math.min( hero.HT, hero.HP + Math.max( 0, gain ) );
			ch.HP = Math.max( 1, Math.round( mine * ch.HT ) );
			blood = 0;
			{ Talent.onArtifactUsed( hero ); CollectorBonus.onUse( hero, ChaliceOfBlood.class ); }
			((Mob) ch).aggro( hero );

			hero.sprite.parent.add( new Beam.HealthRay( ch.sprite.center(), hero.sprite.center() ) );
			ch.sprite.emitter().burst( BloodParticle.BURST, 14 );
			hero.sprite.emitter().burst( BloodParticle.BURST, 8 );
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( Math.max( 0, gain ) ), FloatingText.HEALING );
			ch.sprite.flash();
			Sample.INSTANCE.play( Assets.Sounds.DRINK, 1f, 0.7f );
			Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.6f, 1.2f );
			GLog.p( Messages.get(ChaliceOfBlood.class, "scales_done", ch.name()) );
			hero.sprite.operate( cell );
			hero.spendAndNext( Actor.TICK );
			updateQuickslot();
		}

		@Override
		public String prompt() {
			return Messages.get(ChaliceOfBlood.class, "scales_prompt");
		}
	};

	@Override
	public void execute(Hero hero, String action ) {
		super.execute(hero, action);

		if (action.equals(AC_SCALES)){
			if (!CollectorBonus.active( hero, ChaliceOfBlood.class )) return;
			if (!brimming( hero )) GLog.i( Messages.get(this, "scales_empty", Math.min( 100, 100 * blood / Math.max( 1, hero.HT ) )) );
			else GameScene.selectCell( weigher );
			return;
		}

		if (action.equals(AC_OFFER)){
			final CrimsonGrail grail = CrimsonGrail.of( hero );
			if (grail == null) return;
			final int cost = offerCost();
			if (grail.vitality() < cost){
				GLog.w( Messages.get(this, "offer_lack", cost, grail.vitality()) );
				return;
			}
			GameScene.show(
				new WndOptions(new ItemSprite(this),
						Messages.titleCase(name()),
						Messages.get(this, "offer_warn", cost, grail.vitality()),
						Messages.get(this, "offer_yes"),
						Messages.get(this, "no")) {
					@Override
					protected void onSelect(int index) {
						if (index == 0) offer(Dungeon.hero, grail, cost);
					}
				}
			);
			return;
		}

		if (action.equals(AC_PRICK)){

			int minDmg = minPrickDmg();
			int maxDmg = maxPrickDmg();

			int totalHeroHP = hero.HP + hero.shielding();

			float deathChance = 0;

			if (totalHeroHP <= maxDmg) {
				//initial death chance is the number of results that will kill you divided by total possible results
				//subtract 1 from hero HP as we want to include dmg == hp as a kill
				deathChance = (maxDmg - (totalHeroHP-1)) / (float) ((maxDmg - minDmg)+1);
				if (deathChance < 0.5f) {
					deathChance = (float) Math.pow(2 * deathChance, 2) / 2f;
				} else if (deathChance < 1f) {
					deathChance = 1f - deathChance;
					deathChance = (float) Math.pow(2 * deathChance, 2) / 2f;
					deathChance = 1f - deathChance;
				} else {
					deathChance = 1;
				}
			}

			GameScene.show(
				new WndOptions(new ItemSprite(this),
						Messages.titleCase(name()),
						Messages.get(this, "prick_warn", minDmg, maxDmg, Messages.decimalFormat("#.##", 100*deathChance)),
						Messages.get(this, "yes"),
						Messages.get(this, "no")) {
					@Override
					protected void onSelect(int index) {
						if (index == 0) {
							prick(Dungeon.hero);
						}
					}
				}
			);

		}
	}

	//생명력 값: +0에서 6, 레벨마다 4씩 늘어 +9에서 42
	public int offerCost(){
		return 6 + 4 * level();
	}

	private void offer(Hero hero, CrimsonGrail grail, int cost){
		if (!grail.payLife(hero, cost)) return;
		hero.sprite.operate( hero.pos );
		hero.busy();
		hero.spend(Actor.TICK);
		VampireFX.on( hero.sprite, VampireFX.SIPHON, 0.7f, 0.5f );
		Sample.INSTANCE.play(Assets.Sounds.DRINK, 1f, 0.8f);
		GLog.p( Messages.get(this, "onoffer") );
		upgrade();
		Catalog.countUse(getClass());
	}

	private int minPrickDmg(){
		return (int)Math.ceil(3 + 2.5f*(level()*level()));
	}

	private int maxPrickDmg(){
		return (int)Math.floor(7 + 3.5f*(level()*level()));
	}

	private void prick(Hero hero){
		int damage = Random.NormalIntRange(minPrickDmg(), maxPrickDmg());

		//need to process on-hit effects manually
		Earthroot.Armor armor = hero.buff(Earthroot.Armor.class);
		if (armor != null) {
			damage = armor.absorb(damage);
		}

		if (hero.buff(MagicImmune.class) != null && hero.buff(HolyWard.HolyArmBuff.class) != null){
			damage -= hero.subClass == HeroSubClass.PALADIN ? 3 : 1;
		}

		WandOfLivingEarth.RockArmor rockArmor = hero.buff(WandOfLivingEarth.RockArmor.class);
		if (rockArmor != null) {
			damage = rockArmor.absorb(damage);
		}

		damage -= hero.drRoll();

		hero.sprite.operate( hero.pos );
		hero.busy();
		hero.spend(Actor.TICK);
		GLog.w( Messages.get(this, "onprick") );
		if (damage <= 0){
			damage = 1;
		} else {
			Sample.INSTANCE.play(Assets.Sounds.CURSED);
			hero.sprite.emitter().burst( ShadowParticle.CURSE, 4+(damage/10) );
		}

		hero.damage(damage, this);

		if (!hero.isAlive()) {
			Badges.validateDeathFromFriendlyMagic();
			Dungeon.fail( this );
			GLog.n( Messages.get(this, "ondeath") );
		} else {
			upgrade();
			Catalog.countUse(getClass());
		}
	}

	@Override
	public Item upgrade() {
		if (level() >= 6)
			image = ItemSpriteSheet.ARTIFACT_CHALICE3;
		else if (level() >= 2)
			image = ItemSpriteSheet.ARTIFACT_CHALICE2;
		return super.upgrade();
	}

	private static final String BLOOD = "blood";

	@Override
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		bundle.put( BLOOD, blood );
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		blood = bundle.getInt( BLOOD );
		if (level() >= 7) image = ItemSpriteSheet.ARTIFACT_CHALICE3;
		else if (level() >= 3) image = ItemSpriteSheet.ARTIFACT_CHALICE2;
	}

	@Override
	protected ArtifactBuff passiveBuff() {
		return new chaliceRegen();
	}
	
	@Override
	public void charge(Hero target, float amount) {
		if (cursed || target.buff(MagicImmune.class) != null) return;

		//grants 5 turns of healing up-front, if hero isn't starving
		if (target.isStarving()) return;

		float healDelay = 10f - (1.33f + level()*0.667f);
		healDelay /= amount;
		float heal = 5f/healDelay;
		//effectively 0.5/1/1.5/2/2.5 HP per turn at +0/+6/+8/+9/+10
		if (Random.Float() < heal%1){
			heal++;
		}
		if (heal >= 1f && target.HP < target.HT) {
			target.HP = Math.min(target.HT, target.HP + (int)heal);
			target.sprite.showStatusWithIcon(CharSprite.POSITIVE, Integer.toString((int)heal), FloatingText.HEALING);

			if (target.HP == target.HT && target instanceof Hero) {
				((Hero) target).resting = false;
			}
		}
	}
	
	@Override
	public String desc() {
		String desc = super.desc();

		if (isEquipped (Dungeon.hero)){
			desc += "\n\n";
			if (cursed)
				desc += Messages.get(this, "desc_cursed");
			else if (level() == 0)
				desc += Messages.get(this, "desc_1");
			else if (level() < levelCap)
				desc += Messages.get(this, "desc_2");
			else
				desc += Messages.get(this, "desc_3");
		}

		//모드: 뱀파이어에게만 보이는 설명
		if (Dungeon.hero != null && Dungeon.hero.heroClass == HeroClass.VAMPIRE){
			desc += "\n\n" + Messages.get(this, "desc_vampire", 3 + level(), 20 + 10 * level());
			if (level() < levelCap) desc += " " + Messages.get(this, "desc_offer", offerCost());
		}

		return desc;
	}

	public class chaliceRegen extends ArtifactBuff {
		//see Regeneration.class for effect
	}

}
