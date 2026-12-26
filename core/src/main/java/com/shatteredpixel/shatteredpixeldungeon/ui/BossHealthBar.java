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

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.SPDSettings;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.watabou.noosa.Game;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndInfoMob;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.Callback;

public class BossHealthBar extends Component {

	private Image bar;

	private Image shieldHP;
	private Image hp;
	private Image Dot; //a visual darkening over HP and shield that shows total incoming DOT
	private BitmapText hpText;

	private Button bossInfo;
	private BuffIndicator buffs;

	private static Mob boss;

	private Image skull;
	private Emitter blood;

	private static String asset = Assets.Interfaces.BOSSHP;

	private static BossHealthBar instance;
	private static boolean bleeding;

	private boolean large;

	//모드: 붉은 고룡 전용 체력바 — 원작 체력바 그대로에 금 테두리만 둘러씌우고(바깥으로 BM칸 넘침), 초상은 용 머리
	private boolean dragonLook;
	private static final int BM = 3;
	//처음 나타날 때 막대가 차오름 (1이면 끝남)
	private static float introFill = 1f;

	private static boolean dragonBoss(){
		return boss instanceof RedDragon;
	}

	public static void playIntroFill(){
		introFill = 0f;
	}

	private void rebuild(){
		clear();
		if (buffs != null) BuffIndicator.setBossInstance(null);
		buffs = null;
		createChildren();
		layout();
	}

	public BossHealthBar() {
		super();
		visible = active = (boss != null);
		instance = this;
	}

	@Override
	public synchronized void destroy() {
		super.destroy();
		if (instance == this) instance = null;
		if (buffs != null) BuffIndicator.setBossInstance(null);
	}

	@Override
	protected void createChildren() {
		this.large = SPDSettings.interfaceSize() != 0;
		dragonLook = dragonBoss();
		String asset = dragonLook ? Assets.Interfaces.DRAGON_HP : BossHealthBar.asset;

		if (dragonLook){
			bar = large ? new Image(asset, 0, 22, 134, 36) : new Image(asset, 0, 0, 70, 22);
			add(bar);
			width = bar.width - 2 * BM;
			height = bar.height - 2 * BM;
			shieldHP = large ? new Image(asset, 0, 67, 96, 9) : new Image(asset, 72, 5, 47, 4);
			add(shieldHP);
			hp = large ? new Image(asset, 0, 58, 96, 9) : new Image(asset, 72, 0, 47, 4);
			add(hp);
			Dot = large ? new Image(asset, 0, 58, 96, 9) : new Image(asset, 72, 0, 47, 4);
		} else {
		bar = large ? new Image(asset, 0, 16, 128, 30) : new Image(asset, 0, 0, 64, 16);
		add(bar);

		width = bar.width;
		height = bar.height;

		shieldHP = large ? new Image(asset, 0, 55, 96, 9) : new Image(asset, 71, 5, 47, 4);
		add(shieldHP);

		hp = large ? new Image(asset, 0, 46, 96, 9) : new Image(asset, 71, 0, 47, 4);
		add(hp);

		Dot = large ? new Image(asset, 0, 46, 96, 9) : new Image(asset, 71, 0, 47, 4);
		}
		Dot.hardlight(0, 0, 0);
		Dot.alpha(0.25f);
		add(Dot);

		hpText = new BitmapText(PixelScene.pixelFont);
		hpText.alpha(0.6f);
		add(hpText);

		bossInfo = new Button(){
			@Override
			protected void onClick() {
				super.onClick();
				if (boss != null){
					GameScene.show(com.shatteredpixel.shatteredpixeldungeon.windows.WndCorruptedInfo.of(boss));
				}
			}

			@Override
			protected String hoverText() {
				if (boss != null){
					return boss.name();
				}
				return super.hoverText();
			}
		};
		add(bossInfo);

		if (boss != null) {
			buffs = new BuffIndicator(boss, large);
			BuffIndicator.setBossInstance(buffs);
			add(buffs);
		}

		if (dragonLook) {
			skull = large ? new Image(asset, 100, 58, 24, 24) : new Image(asset, 122, 0, 12, 12);
		} else if (boss != null && large) {
			skull = boss.sprite();
		} else {
			skull = new Image(asset, 64, 0, 6, 6);
		}
		add(skull);

		blood = new Emitter();
		blood.pos(skull);
		blood.pour(BloodParticle.FACTORY, 0.3f);
		blood.autoKill = false;
		blood.on = false;
		add( blood );
	}

	@Override
	protected void layout() {
		//고룡: 테두리 그림만 바깥으로 넘치고, 막대·초상 자리는 원작과 같음
		int bm = dragonLook ? BM : 0;
		bar.x = x - bm;
		bar.y = y - bm;

		hp.x = shieldHP.x = Dot.x = x+(large ? 30 : 15);
		hp.y = shieldHP.y = Dot.y = y+(large ? 2 : 3);

		if (!large) hpText.scale.set(PixelScene.align(0.5f));
		hpText.x = hp.x + (large ? (96-hpText.width())/2f : 1);
		hpText.y = hp.y + (hp.height - (hpText.baseLine()+hpText.scale.y))/2f;
		hpText.y -= 0.001f; //prefer to be slightly higher
		PixelScene.align(hpText);

		bossInfo.setRect(x, y, width, height);

		if (buffs != null) {
			buffs.maxBuffs = 12;
			if (large) {
				//little extra width here for a 6th column
				buffs.setRect(hp.x+1, hp.y + 12, 102, 34);
			} else {
				buffs.setRect(hp.x, hp.y + 5, 47, 16);
			}
		}

		int paneSize = large ? 30 : 16;

		if (skull.height() > 24 || skull.width() > 24){
			skull.scale.set(skull.scale.x * PixelScene.align(24f/Math.max(skull.width(), skull.height())));
		}

		skull.x = x + (paneSize - skull.width())/2f;
		skull.y = y + (paneSize - skull.height())/2f;
	}

	@Override
	public void update() {
		super.update();
		if (boss != null){
			//모드: 무릎을 꿇은 왕도의 보스는 싸움이 끝난 것
			if (!boss.isAlive() || !Dungeon.level.mobs.contains(boss)
					|| (boss instanceof com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites.Fallen && ((com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites.Fallen) boss).downed())){
				boss = null;
				visible = active = false;
				if (buffs != null) {
					BuffIndicator.setBossInstance(null);
					remove(buffs);
					buffs.destroy();
					buffs = null;
				}
			} else {

				int health = boss.HP;
				int shield = boss.shielding();
				int incomingDOT = boss.incomingDOT();
				int max = boss.HT;

				float healthPercent = health/(float)max;
				float shieldPercent = shield/(float)max;
				float DOTPercent    = incomingDOT/(float)max;

				if (introFill < 1f){
					introFill = Math.min(1f, introFill + Game.elapsed / 1.2f);
					float k = introFill * introFill * (3 - 2 * introFill);
					healthPercent *= k;
					shieldPercent *= k;
					DOTPercent *= k;
				}

				if (healthPercent + shieldPercent > 1f){
					float excess = healthPercent + shieldPercent;
					healthPercent /= excess;
					shieldPercent /= excess;
					DOTPercent    /= excess;
				}

				hp.scale.x = healthPercent;
				shieldHP.scale.x = healthPercent + shieldPercent;

				Dot.scale.x = Math.min(DOTPercent, shieldHP.scale.x);
				Dot.x = shieldHP.x + shieldHP.width() - Dot.width();

				if (bleeding != blood.on){
					if (bleeding)   skull.tint( 0xcc0000, large ? 0.3f : 0.6f );
					else            skull.resetColor();
					bringToFront(blood);
					blood.pos(skull);
					blood.on = bleeding;
				}

				if (shield <= 0){
					hpText.text(health + "/" + max);
				} else {
					hpText.text(health + "+" + shield +  "/" + max);
				}
				hpText.measure();
				hpText.x = hp.x + (large ? (96-hpText.width())/2f : 1);

			}
		}
	}

	public static void assignBoss(Mob boss){
		assignBoss(boss, false);
	}

	public static void assignBoss(Mob boss, boolean forceSpriteRefresh){
		if (BossHealthBar.boss == boss && instance != null) {
			//re-assign sprite if it has changed
			if (forceSpriteRefresh && instance.large && !instance.dragonLook){
				ShatteredPixelDungeon.runOnRenderThread(new Callback() {
					@Override
					public void call() {
						instance.remove(instance.skull);
						instance.skull.destroy();
						instance.skull = boss.sprite();
						instance.add(instance.skull);
						instance.layout();
					}
				});
			}
			return;
		}
		BossHealthBar.boss = boss;
		bleed(false);
		if (instance != null) {
			ShatteredPixelDungeon.runOnRenderThread(new Callback() {
				@Override
				public void call() {
					instance.visible = instance.active = true;
					if (instance.dragonLook != dragonBoss()){
						instance.rebuild();
					}
					if (boss != null){
						if (instance.large && !instance.dragonLook){
							if (instance.skull != null){
								instance.remove(instance.skull);
								instance.skull.destroy();
							}
							instance.skull = boss.sprite();
							instance.add(instance.skull);
						}
						if (instance.buffs != null){
							instance.remove(instance.buffs);
							instance.buffs.destroy();
						}
						instance.buffs = new BuffIndicator(boss, instance.large);
						BuffIndicator.setBossInstance(instance.buffs);
						instance.add(instance.buffs);
						instance.layout();
					}
				}
			});
		}
	}
	
	public static boolean isAssigned(){
		return boss != null && boss.isAlive() && Dungeon.level.mobs.contains(boss);
	}

	public static void bleed(boolean value){
		bleeding = value;
	}

	public static boolean isBleeding(){
		return isAssigned() && bleeding;
	}

}
